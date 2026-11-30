"""
Thành viên 1 (Team Lead & Data Engineer):
Tiền xử lý dữ liệu, chuẩn hóa schema, tạo đặc trưng (Feature Engineering)
và thống kê KPI tổng quan cho Đề tài 18: Phân tích & trực quan hóa dữ liệu vận chuyển.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# Đường dẫn chuẩn của dự án
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"


# Ánh xạ linh hoạt các tên cột phổ biến từ các bộ Kaggle "Logistics and Supply Chain"
COLUMN_ALIASES = {
    "order_id": ["order_id", "order id", "shipment_id", "id", "tracking_id"],
    "order_date": ["order_date", "order date (dateorders)", "order date", "timestamp", "ship_date"],
    "delivery_date": ["delivery_date", "shipping date (dateorders)", "shipping date", "actual_delivery_date"],
    "region": ["region", "order region", "market", "destination_region", "country", "order country"],
    "carrier": ["carrier", "shipping mode", "shipping_mode", "transport_mode", "logistics_partner"],
    "product_category": ["product_category", "category name", "category", "product_type", "item_category"],
    "order_priority": ["order_priority", "priority", "delivery_priority", "customer segment", "risk classification"],
    "scheduled_days": ["scheduled_days", "days for shipment (scheduled)", "planned_days", "estimated_days"],
    "actual_days": ["actual_days", "days for shipping (real)", "delivery_days", "transit_days"],
    "is_late": ["is_late", "late_delivery_risk", "late_delivery", "delayed"],
    "shipping_cost": ["shipping_cost", "freight_cost", "sales", "order item total", "cost"],
    "distance_km": ["distance_km", "distance", "route_distance"],
    "weight_kg": ["weight_kg", "weight", "package_weight"],
}


def generate_sample_dataset(output_path: Path, n_rows: int = 3000, seed: int = 42) -> Path:
    """Tạo bộ dữ liệu mẫu mô phỏng Kaggle Logistics & Supply Chain khi chưa có file CSV thật."""
    rng = np.random.default_rng(seed)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    regions = ["Miền Bắc", "Miền Trung", "Miền Nam", "Tây Nguyên", "ĐBSCL"]
    carriers = ["Giao Hàng Nhanh", "Viettel Post", "J&T Express", "Ninja Van", "VNPost"]
    categories = ["Điện tử", "Thời trang", "Gia dụng", "Thực phẩm khô", "Mỹ phẩm"]
    priorities = ["Thấp", "Trung bình", "Cao", "Hỏa tốc"]

    order_dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(
        rng.integers(0, 365, size=n_rows), unit="D"
    )
    region_col = rng.choice(regions, size=n_rows, p=[0.28, 0.18, 0.32, 0.10, 0.12])
    carrier_col = rng.choice(carriers, size=n_rows, p=[0.25, 0.25, 0.20, 0.15, 0.15])
    category_col = rng.choice(categories, size=n_rows)
    priority_col = rng.choice(priorities, size=n_rows, p=[0.25, 0.45, 0.20, 0.10])

    scheduled_days = rng.integers(2, 6, size=n_rows)

    # Tạo độ trễ có quy luật theo khu vực, đơn vị vận chuyển và tháng cao điểm (tháng 11-12)
    extra_delay = rng.normal(loc=0.0, scale=1.1, size=n_rows)
    extra_delay += np.where(np.isin(region_col, ["Tây Nguyên", "ĐBSCL"]), 1.1, 0.0)
    extra_delay += np.where(carrier_col == "VNPost", 0.8, 0.0)
    extra_delay += np.where(pd.Series(order_dates).dt.month.isin([11, 12]).to_numpy(), 0.9, 0.0)

    actual_days = np.clip(np.round(scheduled_days + extra_delay).astype(int), 1, 15)
    delivery_dates = order_dates + pd.to_timedelta(actual_days, unit="D")

    df_sample = pd.DataFrame({
        "order_id": [f"ORD-{100000 + i}" for i in range(n_rows)],
        "order_date": order_dates.strftime("%Y-%m-%d"),
        "delivery_date": delivery_dates.strftime("%Y-%m-%d"),
        "region": region_col,
        "carrier": carrier_col,
        "product_category": category_col,
        "order_priority": priority_col,
        "scheduled_days": scheduled_days,
        "actual_days": actual_days,
        "shipping_cost": np.round(rng.uniform(15000, 180000, size=n_rows), -3),
        "distance_km": np.round(rng.uniform(10, 1200, size=n_rows), 1),
        "weight_kg": np.round(rng.uniform(0.3, 25.0, size=n_rows), 2),
    })

    # Cố tình thêm một ít lỗi dữ liệu nhỏ để bước làm sạch xử lý thực tế
    df_sample.loc[rng.choice(n_rows, size=25, replace=False), "shipping_cost"] = np.nan
    df_sample.loc[rng.choice(n_rows, size=10, replace=False), "carrier"] = np.nan
    df_sample = pd.concat([df_sample, df_sample.iloc[:15]], ignore_index=True)

    df_sample.to_csv(output_path, index=False, encoding="utf-8-sig")
    return output_path


def find_raw_csv() -> tuple[Path, bool]:
    """Tìm file CSV trong data/raw/. Nếu chưa có, tự động tạo file mẫu."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    csv_files = sorted(RAW_DIR.glob("*.csv"))
    real_files = [f for f in csv_files if f.name != "sample_logistics_supply_chain.csv"]
    if real_files:
        return real_files[0], False

    sample_path = RAW_DIR / "sample_logistics_supply_chain.csv"
    if not sample_path.exists():
        generate_sample_dataset(sample_path)
    return sample_path, True


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Chuẩn hóa tên cột về schema thống nhất cho cả nhóm."""
    lower_to_orig = {col.strip().lower(): col for col in df.columns}
    rename_map = {}

    for std_name, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in lower_to_orig:
                rename_map[lower_to_orig[alias]] = std_name
                break

    df = df.rename(columns=rename_map).copy()
    return df


def clean_and_engineer_features(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Làm sạch dữ liệu, xử lý ngoại lai và tạo các biến phân tích giao trễ."""
    stats_log = {"initial_rows": len(df), "initial_cols": df.shape[1]}

    # 1. Loại bỏ dòng trùng lặp
    dup_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()
    stats_log["duplicates_removed"] = dup_count

    # 2. Chuẩn hóa kiểu ngày tháng
    for date_col in ["order_date", "delivery_date"]:
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

    # Loại bỏ dòng thiếu ngày đặt nếu có order_date
    if "order_date" in df.columns:
        before = len(df)
        df = df.dropna(subset=["order_date"]).copy()
        stats_log["invalid_order_date_removed"] = before - len(df)

    # 3. Tính hoặc chuẩn hóa actual_days, scheduled_days, delay_days, is_late
    if "actual_days" not in df.columns and {"order_date", "delivery_date"}.issubset(df.columns):
        df["actual_days"] = (df["delivery_date"] - df["order_date"]).dt.days

    for num_col in ["scheduled_days", "actual_days", "shipping_cost", "distance_km", "weight_kg"]:
        if num_col in df.columns:
            df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    # Điền giá trị thiếu hợp lý
    for cat_col in ["region", "carrier", "product_category", "order_priority"]:
        if cat_col in df.columns:
            df[cat_col] = df[cat_col].fillna("Unknown").astype(str).str.strip()

    for num_col in ["shipping_cost", "distance_km", "weight_kg", "scheduled_days", "actual_days"]:
        if num_col in df.columns and df[num_col].isna().any():
            df[num_col] = df[num_col].fillna(df[num_col].median())

    # Loại bỏ ngoại lai phi logic (thời gian giao < 0 hoặc quá lớn > 60 ngày)
    if "actual_days" in df.columns:
        before = len(df)
        df = df[(df["actual_days"] >= 0) & (df["actual_days"] <= 60)].copy()
        stats_log["outliers_removed"] = before - len(df)

    # Tính delay_days và nhãn is_late
    if {"actual_days", "scheduled_days"}.issubset(df.columns):
        df["delay_days"] = df["actual_days"] - df["scheduled_days"]
        if "is_late" not in df.columns:
            df["is_late"] = (df["delay_days"] > 0).astype(int)
    elif "is_late" in df.columns:
        df["is_late"] = pd.to_numeric(df["is_late"], errors="coerce").fillna(0).astype(int)

    # 4. Feature engineering theo thời gian (phục vụ TV3 & TV4)
    if "order_date" in df.columns:
        df["order_year"] = df["order_date"].dt.year
        df["order_month"] = df["order_date"].dt.month
        df["order_quarter"] = df["order_date"].dt.quarter
        df["order_dayofweek"] = df["order_date"].dt.day_name()
        df["is_weekend"] = df["order_date"].dt.dayofweek.isin([5, 6]).astype(int)

    stats_log["final_rows"] = len(df)
    stats_log["final_cols"] = df.shape[1]
    return df, stats_log


def compute_kpi_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Tính bảng KPI tổng quan toàn hệ thống."""
    total_orders = len(df)
    late_orders = int(df["is_late"].sum()) if "is_late" in df.columns else 0
    late_rate = (late_orders / total_orders * 100) if total_orders > 0 else 0.0

    kpis = [
        ("Tổng số đơn hàng", f"{total_orders:,}"),
        ("Số đơn giao trễ", f"{late_orders:,}"),
        ("Tỷ lệ giao trễ (%)", f"{late_rate:.2f}%"),
    ]
    if "actual_days" in df.columns:
        kpis.extend([
            ("Thời gian giao trung bình (ngày)", f"{df['actual_days'].mean():.2f}"),
            ("Thời gian giao trung vị (ngày)", f"{df['actual_days'].median():.2f}"),
            ("Độ lệch chuẩn thời gian giao (ngày)", f"{df['actual_days'].std():.2f}"),
        ])
    if "delay_days" in df.columns:
        late_only = df[df["delay_days"] > 0]["delay_days"]
        avg_delay_when_late = late_only.mean() if len(late_only) > 0 else 0.0
        kpis.append(("Số ngày trễ TB (nhóm đơn trễ)", f"{avg_delay_when_late:.2f}"))

    return pd.DataFrame(kpis, columns=["Chỉ số KPI", "Giá trị"])


def plot_overview(df: pd.DataFrame, output_path: Path) -> None:
    """Vẽ biểu đồ tổng quan tỷ lệ giao trễ và phân phối thời gian giao hàng."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))

    # Biểu đồ 1: Tỷ lệ Đúng hạn vs Giao trễ
    counts = df["is_late"].value_counts().sort_index()
    labels = ["Đúng hạn / Sớm", "Giao trễ"]
    values = [counts.get(0, 0), counts.get(1, 0)]
    colors = ["#2E86AB", "#E63946"]

    axes[0].pie(
        values,
        labels=labels,
        autopct="%1.1f%%",
        startangle=90,
        colors=colors,
        wedgeprops={"edgecolor": "white", "linewidth": 1.5},
    )
    axes[0].set_title("Tỷ lệ giao hàng toàn hệ thống", fontsize=12, fontweight="bold")

    # Biểu đồ 2: Phân phối thời gian giao hàng thực tế
    if "actual_days" in df.columns:
        axes[1].hist(df["actual_days"], bins=15, color="#457B9D", edgecolor="white", alpha=0.9)
        mean_val = df["actual_days"].mean()
        axes[1].axvline(mean_val, color="#E63946", linestyle="--", linewidth=2, label=f"Trung bình: {mean_val:.2f} ngày")
        axes[1].set_title("Phân phối thời gian giao hàng thực tế", fontsize=12, fontweight="bold")
        axes[1].set_xlabel("Số ngày giao thực tế")
        axes[1].set_ylabel("Số lượng đơn hàng")
        axes[1].legend()
        axes[1].grid(axis="y", linestyle=":", alpha=0.5)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    raw_path, is_sample = find_raw_csv()
    print(f"Đang đọc dữ liệu từ: {raw_path}")
    if is_sample:
        print("Lưu ý: Đang dùng dữ liệu mẫu vì chưa có file Kaggle CSV trong data/raw/.")

    try:
        df_raw = pd.read_csv(raw_path, encoding="utf-8")
    except UnicodeDecodeError:
        df_raw = pd.read_csv(raw_path, encoding="latin-1")
    df_std = standardize_columns(df_raw)
    df_clean, stats_log = clean_and_engineer_features(df_std)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    clean_path = PROCESSED_DIR / "cleaned_logistics.csv"
    df_clean.to_csv(clean_path, index=False, encoding="utf-8-sig")

    kpi_df = compute_kpi_summary(df_clean)
    kpi_path = OUTPUT_DIR / "tv1_kpi_summary.csv"
    kpi_df.to_csv(kpi_path, index=False, encoding="utf-8-sig")

    fig_path = OUTPUT_DIR / "tv1_kpi_overview.png"
    plot_overview(df_clean, fig_path)

    print("\n--- NHẬT KÝ LÀM SẠCH DỮ LIỆU ---")
    for k, v in stats_log.items():
        print(f"  - {k}: {v}")

    print("\n--- BẢNG KPI TỔNG QUAN ---")
    print(kpi_df.to_string(index=False))
    print(f"\nĐã xuất dữ liệu sạch tại: {clean_path}")
    print(f"Đã xuất bảng KPI tại: {kpi_path}")
    print(f"Đã xuất biểu đồ tổng quan tại: {fig_path}")


if __name__ == "__main__":
    main()
