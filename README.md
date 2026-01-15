# 氣象與空氣品質網格資料集 (NPZ 格式說明)

本資料集由原始 `surfgrid_RCEC` 文字檔轉換而來，儲存為 Python NumPy 壓縮格式 (`.npz`)。資料依據 **年份** 分檔儲存。

## 1. 檔案命名規則
檔案位於 `processed_data/` 目錄下，格式如下：
*   `2020_meteo.npz`
*   `2021_meteo.npz`
*   ...

## 2. 資料維度定義
主要張量 (Tensor) 的形狀為 **`(N, 48, 157, 103)`**，各維度意義如下：
*   **Day (N)**: 該年份中包含的預報場次（資料夾）總數。
*   **Hour (48)**: 每個場次包含的未來 48 小時預報資料。
*   **Height (157)**: 網格垂直維度 (對應緯度)。
*   **Width (103)**: 網格水平維度 (對應經度)。

## 3. 檔案內容 (Keys)
每個 `.npz` 檔案包含以下鍵值 (Keys)：

| Key | Shape (形狀) | 資料類型 | 說明 | 單位 |
| :--- | :--- | :--- | :--- | :--- |
| **`pm25`** | `(N, 48, 157, 103)` | float32 | 細懸浮微粒濃度 | $\mu g/m^3$ |
| **`wind_speed`** | `(N, 48, 157, 103)` | float32 | 風速 | $m/s$ |
| **`wind_dir`** | `(N, 48, 157, 103)` | float32 | 風向 | 度 (Degree) |
| **`lat`** | `(157, 103)` | float32 | 緯度網格 | Degree |
| **`lon`** | `(157, 103)` | float32 | 經度網格 | Degree |
| **`folder_names`** | `(N,)` | string | 原始資料夾名稱 (日期索引) | - |

## 4. 預處理註記
*   **方向翻轉**: 原始文字檔的網格排列是從地圖「左下角」開始。為了方便視覺化與矩陣操作，**本資料集已執行 `np.flipud` (上下翻轉)**。
    *   直接使用 `plt.imshow()` 繪圖時，台灣地圖即為正向（北上南下）。
    *   `lat` 與 `lon` 網格矩陣也已同步翻轉。
*   **變數篩選**: 僅保留 PM2.5、風速、風向；溫度與濕度已被移除。

## 5. Python 讀取範例

```python
import numpy as np
import matplotlib.pyplot as plt

# 1. 載入 2020 年資料
data = np.load('processed_data/2020_meteo.npz')

# 2. 取得數據
pm25 = data['pm25']          # Shape: (Day, 48, 157, 103)
dates = data['folder_names'] # Shape: (Day,)
lat = data['lat']            # Shape: (157, 103)

# 3. 顯示資訊
print(f"總天數: {pm25.shape[0]}")
print(f"第一筆資料日期: {dates[0]}")

# 4. 簡易繪圖 (取第 0 天, 第 0 小時)
plt.imshow(pm25[0, 0, :, :], cmap='jet')
plt.colorbar(label='PM2.5')
plt.title(f"PM2.5 Map - {dates[0]}")
plt.show()
```