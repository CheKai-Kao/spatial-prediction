import os
import glob
import numpy as np
import pandas as pd
from tqdm import tqdm
from collections import defaultdict

def process_data_by_year_light(root_dir, output_dir='processed_data'):
    # --- 1. 參數設定 ---
    GRID_H = 157
    GRID_W = 103
    EXPECTED_ROWS = 16171
    HOURS_PER_FOLDER = 48
    
    # 欄位索引 (0-based)
    # 原始順序: 1:Lat, 2:Lon, 3:PM10, 4:PM2.5, ..., 7:WS, 8:WD, 9:Temp, 10:RH
    IDX_LAT  = 0
    IDX_LON  = 1
    IDX_PM25 = 3
    IDX_WS   = 6  # 風速
    IDX_WD   = 7  # 風向
    
    # 建立輸出目錄
    os.makedirs(output_dir, exist_ok=True)
    
    # 固定的經緯度 (跨年份共用)
    fixed_lat = None
    fixed_lon = None
    
    # --- 2. 掃描並按年份分組資料夾 ---
    print("正在掃描資料夾並按年份分組...")
    all_folders = sorted(glob.glob(os.path.join(root_dir, 'surfgrid_RCEC_*')))
    
    if not all_folders:
        print("未找到資料夾。")
        return

    # 使用字典將資料夾分類: {'2020': [path1, path2...], '2021': [...]}
    folders_by_year = defaultdict(list)
    
    for folder in all_folders:
        folder_name = os.path.basename(folder)
        try:
            # 假設格式 surfgrid_RCEC_YYYYMMDD
            date_part = folder_name.split('_')[-1] # 取得 YYYYMMDD
            year = date_part[:4]                   # 取得 YYYY
            folders_by_year[year].append(folder)
        except:
            print(f"無法解析年份: {folder_name}，跳過。")

    print(f"共發現年份: {list(folders_by_year.keys())}")

    # --- 3. 逐年處理 ---
    for year, folders in sorted(folders_by_year.items()):
        print(f"\n>>> 正在處理年份: {year} (共 {len(folders)} 個場次)")
        
        # 初始化該年份的暫存容器 (移除 temp 與 rh)
        year_store = {
            'pm25': [], 
            'ws': [], 
            'wd': []
        }
        year_folder_names = []

        # 遍歷該年份的資料夾
        for folder in tqdm(folders, desc=f"Processing {year}"):
            txt_files = sorted(glob.glob(os.path.join(folder, '*.txt')))
            
            if len(txt_files) != HOURS_PER_FOLDER:
                continue 
            
            # 暫存該 Day 的 48 小時數據
            day_buffer = {'pm25': [], 'ws': [], 'wd': []}
            valid_folder = True
            
            for file_path in txt_files:
                try:
                    df = pd.read_csv(file_path, sep=r'\s+', header=None)
                    
                    if len(df) != EXPECTED_ROWS:
                        valid_folder = False; break
                    
                    # 內部函式: 提取 -> Reshape -> FlipUD
                    def get_flipped_grid(col_idx):
                        grid = df.iloc[:, col_idx].values.reshape(GRID_H, GRID_W)
                        return np.flipud(grid)
                    
                    # 存入 Buffer (只存 PM2.5, 風速, 風向)
                    day_buffer['pm25'].append(get_flipped_grid(IDX_PM25))
                    day_buffer['ws'].append(get_flipped_grid(IDX_WS))
                    day_buffer['wd'].append(get_flipped_grid(IDX_WD))
                    
                    # 抓取經緯度 (如果是整個程式第一次遇到有效檔案)
                    if fixed_lat is None:
                        fixed_lat = get_flipped_grid(IDX_LAT)
                        fixed_lon = get_flipped_grid(IDX_LON)
                        
                except Exception as e:
                    print(f"Error reading {file_path}: {e}")
                    valid_folder = False
                    break
            
            # 若該 Day 完整，加入年份列表
            if valid_folder:
                year_store['pm25'].append(np.array(day_buffer['pm25'], dtype=np.float32))
                year_store['ws'].append(np.array(day_buffer['ws'], dtype=np.float32))
                year_store['wd'].append(np.array(day_buffer['wd'], dtype=np.float32))
                
                year_folder_names.append(os.path.basename(folder))

        # --- 4. 該年份存檔 ---
        if not year_folder_names:
            print(f"年份 {year} 沒有有效資料，跳過存檔。")
            continue

        output_path = os.path.join(output_dir, f"{year}_meteo.npz")
        
        # Stack & Save
        print(f"正在堆疊並儲存 {year} 資料...")
        np.savez_compressed(
            output_path,
            pm25=np.stack(year_store['pm25'], axis=0),        # Shape: [Day, 48, 157, 103]
            wind_speed=np.stack(year_store['ws'], axis=0),    # Shape: [Day, 48, 157, 103]
            wind_dir=np.stack(year_store['wd'], axis=0),      # Shape: [Day, 48, 157, 103]
            lat=fixed_lat,
            lon=fixed_lon,
            folder_names=np.array(year_folder_names)
        )
        print(f"--> 已儲存: {output_path}")
        
        # 釋放記憶體
        del year_store
        del year_folder_names

    print("\n========= 所有年份處理完成 =========")

if __name__ == "__main__":
    process_data_by_year_light('raw_data', 'processed_data')