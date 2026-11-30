"""
Chương trình chính (main.py) điều phối chạy toàn bộ pipeline Đề tài 18 (Nhóm 5):
  TV1 (Tiền xử lý & KPI) -> TV2 (Khu vực & ĐVVC) -> TV3 (Thời điểm & Loại hàng)
  -> TV4 (Đa yếu tố & Tương quan) -> TV5 (Tổng hợp Insights & Đề xuất)
"""

import sys
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import tv1_data_cleaning as tv1
from tv2_region_carrier import run_tv2
from tv3_time_product import run_tv3
from tv4_multivariate import run_tv4
from tv5_insights_report import run_tv5


def main() -> None:
    print("============================================================")
    print("ĐỀ TÀI 18: PHÂN TÍCH & TRỰC QUAN HÓA DỮ LIỆU VẬN CHUYỂN")
    print("============================================================")

    # Bước 1 (TV1): Tiền xử lý & xuất cleaned_logistics.csv
    tv1.main()

    clean_path = BASE_DIR / "data" / "processed" / "cleaned_logistics.csv"
    output_dir = BASE_DIR / "outputs"
    df = pd.read_csv(clean_path, low_memory=False)

    # Bước 2-5 (TV2 -> TV5)
    tv2_res = run_tv2(df, output_dir)
    tv3_res = run_tv3(df, output_dir)
    tv4_res = run_tv4(df, output_dir)
    run_tv5(df, tv2_res, tv3_res, tv4_res, output_dir)

    print(f"\n[HOÀN TẤT] Toàn bộ bảng và biểu đồ đã được lưu tại: {output_dir}")


if __name__ == "__main__":
    main()
