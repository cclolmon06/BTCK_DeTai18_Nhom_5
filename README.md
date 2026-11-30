# Đề tài 18 (Nâng cao): Phân tích & Trực quan hóa Dữ liệu Vận chuyển

> **Môn học:** Ngôn ngữ lập trình Python (`124100`) — Bài tập cuối kỳ (Nhóm 5)  
> **Bộ dữ liệu:** Kaggle *DataCo Smart Supply Chain / Logistics and Supply Chain* (**180.519** bản ghi)

---

## 1. Phân công nhiệm vụ (Nhóm 5)

| STT | Thành viên | Nhiệm vụ chính | Tỷ lệ |
| :-: | :--- | :--- | :-: |
| 1 | **Nhóm trưởng (`TV1`)** | Tiền xử lý dữ liệu Kaggle, chuẩn hóa schema, tạo đặc trưng, thống kê KPI tổng quan và điều phối pipeline | 20% |
| 2 | **Thành viên 2 (`TV2`)** | Phân tích tỷ lệ giao trễ & thời gian giao TB theo khu vực, phương thức vận chuyển; xếp hạng hiệu suất | 20% |
| 3 | **Thành viên 3 (`TV3`)** | Phân tích xu hướng theo tháng/quý, top loại hàng, phân khúc và ma trận Tháng × Loại hàng | 20% |
| 4 | **Thành viên 4 (`TV4`)** | Khoanh vùng điểm nghẽn đa chiều (Khu vực × Quý × Loại hàng × ĐVVC), phân tích tương quan định lượng | 20% |
| 5 | **Thành viên 5 (`TV5`)** | Chuẩn hóa trực quan, tổng hợp phát hiện từ số liệu, đề xuất giải pháp cải thiện | 20% |

---

## 2. Cấu trúc thư mục

```text
BTCK_DeTai18_Nhom_5/
├── data/
│   ├── raw/
│   │   └── DataCoSupplyChainDataset.csv       # Dữ liệu gốc Kaggle (180.519 dòng)
│   └── processed/
│       └── cleaned_logistics.csv              # Dữ liệu đã làm sạch & bổ sung đặc trưng
├── src/
│   ├── tv1_data_cleaning.py                   # TV1: Làm sạch dữ liệu, feature engineering & KPI tổng quan
│   ├── tv2_region_carrier.py                  # TV2: Phân tích theo khu vực & phương thức vận chuyển
│   ├── tv3_time_product.py                    # TV3: Phân tích xu hướng thời gian & loại hàng
│   ├── tv4_multivariate.py                    # TV4: Phân tích đa yếu tố & ma trận tương quan
│   └── tv5_insights_report.py                 # TV5: Tổng hợp insights & xuất báo cáo đề xuất
├── outputs/
│   ├── tv1_kpi_overview.png                   # Biểu đồ KPI tổng quan
│   ├── tv1_kpi_summary.csv                    # Bảng KPI tổng hợp
│   ├── tv2_boxplot_delivery_time.png          # Boxplot thời gian giao hàng theo phương thức
│   ├── tv2_region_carrier_late_rate.png       # Tỷ lệ giao trễ theo khu vực & phương thức
│   ├── tv2_carrier_summary.csv                # Thống kê theo phương thức giao
│   ├── tv2_region_summary.csv                 # Thống kê theo khu vực
│   ├── tv3_monthly_trend.png                  # Xu hướng giao trễ theo tháng
│   ├── tv3_heatmap_month_category.png         # Heatmap Tháng × Loại hàng
│   ├── tv3_monthly_summary.csv                # Thống kê theo tháng
│   ├── tv3_top12_categories.csv               # Top 12 nhóm hàng
│   ├── tv4_correlation_and_bottlenecks.png    # Tương quan định lượng & điểm nghẽn đa chiều
│   ├── tv4_bottleneck_combinations.csv        # Danh sách tổ hợp điểm nghẽn
│   ├── tv4_correlation_matrix.csv             # Ma trận tương quan
│   └── tv5_insights_recommendations.txt       # Tổng hợp phát hiện & đề xuất cải thiện
└── main.py                                    # Điểm chạy chính điều phối TV1 -> TV5
```

---

## 3. Kiến thức học phần đã vận dụng (Đề cương `124100`)

Dự án áp dụng các nội dung cốt lõi trong Đề cương chi tiết học phần **Ngôn ngữ lập trình Python (`124100`)**:

| Chương / Chuẩn đầu ra | Kiến thức đã vận dụng trong dự án |
| :--- | :--- |
| **Chương 1 (`CLO1`)**<br>*Tổng quan & Python cho Khoa học dữ liệu* | Xây dựng quy trình phân tích dữ liệu logistics end-to-end bằng hệ sinh thái Python. |
| **Chương 2 (`CLO1`)**<br>*Lập trình Python cơ bản* | Sử dụng cấu trúc dữ liệu (`dict`, `list`, `tuple`), cấu trúc điều khiển, vòng lặp, hàm, phân tách module (`src/tv1..tv5` + `main.py`), đọc/ghi tệp (`Path`, CSV, TXT) và xử lý ngoại lệ. |
| **Chương 4 (`CLO2`, `CLO3`)**<br>*Thư viện tính toán khoa học & trực quan hóa* | • **NumPy:** Xử lý mảng, tính toán điều kiện, thống kê định lượng và ma trận tương quan (`r`).<br>• **Pandas:** Đọc dữ liệu lớn (`180.519` dòng), làm sạch, chuẩn hóa schema, feature engineering (`actual_days`, `scheduled_days`, `delay_days`, `is_late`), `groupby` & tổng hợp đa chiều.<br>• **Matplotlib:** Vẽ các biểu đồ KPI tổng quan, Boxplot thời gian giao, biểu đồ cột so sánh khu vực/ĐVVC, biểu đồ xu hướng theo tháng và Heatmap `Tháng × Loại hàng`. |

---

## 4. Hướng dẫn cài đặt & chạy chương trình

### Yêu cầu môi trường
- Python **3.10+**
- Các thư viện: `pandas`, `numpy`, `matplotlib`

```bash
pip install pandas numpy matplotlib
```

### Chạy toàn bộ pipeline
```bash
python main.py
```

Chương trình sẽ tuần tự thực thi từ `TV1` đến `TV5`, sinh dữ liệu sạch vào `data/processed/cleaned_logistics.csv` và xuất toàn bộ bảng CSV, biểu đồ PNG cùng báo cáo tổng hợp vào thư mục `outputs/`.

---

## 5. Các phát hiện chính (Key Insights)

1. **Tổng quan toàn hệ thống:** Trên **180.519 đơn hàng**, có **98.977 đơn giao trễ (54,83%)**, thời gian giao thực tế trung bình là **3,50 ngày** (nhóm đơn trễ chậm trung bình **1,62 ngày**).
2. **Nguyên nhân lớn nhất nằm ở cam kết phương thức giao (`Shipping Mode`):**
   - **First Class** có tỷ lệ trễ lên tới **95,32%** (27.814 đơn, thời gian giao thực tế TB **2,00 ngày** trong khi cam kết `scheduled_days` chỉ 1 ngày).
   - **Second Class** trễ **76,63%** (35.216 đơn, TG giao TB **3,99 ngày**).
   - **Standard Class** (107.752 đơn) ổn định nhất với tỷ lệ trễ **38,07%**.
3. **Phân bố theo khu vực:** **Central Africa (57,96%)**, **South Asia (56,27%)**, **East Africa (55,94%)** và **Western Europe (55,85%, 27.109 đơn)** có tỷ lệ trễ cao nhất; **Canada (48,80%, 3,33 ngày)** đạt hiệu suất tốt nhất.
4. **Tính mùa vụ & loại hàng:** Tỷ lệ trễ dao động quanh **54,06% – 55,79%**, cao điểm rơi vào **Tháng 8 (55,79%)** và **Tháng 12 (55,34%)**; nhóm **Electronics (56,08%)** và **Shop By Sport (55,15%)** trễ cao hơn mặt bằng chung.
5. **Tương quan định lượng:** `scheduled_days` tương quan nghịch khá mạnh với `is_late` (**`r = -0.369`**), trong khi giá trị/chi phí đơn hàng (`shipping_cost`, **`r = -0.004`**) hầu như không ảnh hưởng — khẳng định việc đặt thời gian cam kết quá ngắn gây vỡ SLA.

---

## 6. Đề xuất cải thiện

- **Điều chỉnh SLA (`scheduled_days`) cho First Class & Second Class:** Tăng thời gian dự kiến gói First Class từ 1 ngày lên **2 ngày** để khớp thực tế trung bình 2,00 ngày, giảm tình trạng vỡ SLA giả tạo.
- **Khuyến khích chuyển sang Standard Class:** Ưu tiên Standard Class (đúng hạn > 61,9%) cho các đơn hàng không khẩn cấp.
- **Tối ưu tuyến Western Europe & South Asia:** Tập trung cải thiện đối tác giao chặng cuối tại 2 khu vực có sản lượng và tỷ lệ trễ lớn nhất.
- **Tăng năng lực điều phối cao điểm Tháng 8 & Tháng 12:** Bổ sung nhân lực xử lý trước mùa cao điểm cho nhóm hàng Electronics và các tổ hợp điểm nghẽn `First Class`.
