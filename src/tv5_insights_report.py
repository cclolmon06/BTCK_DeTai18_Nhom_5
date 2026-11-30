"""
Thành viên 5 (Trần Lý Ngọc Sơn - 077207008569):
Tổng hợp Insights & Đề xuất cải thiện dựa trên số liệu từ TV1-TV4.
"""

from pathlib import Path
import pandas as pd


def run_tv5(df: pd.DataFrame, tv2_res: dict, tv3_res: dict, tv4_res: dict, output_dir: Path) -> None:
    """Tổng hợp phát hiện chính & xuất file đề xuất dựa trên số liệu."""
    output_dir.mkdir(parents=True, exist_ok=True)
    total = len(df)
    late_rate = df["is_late"].mean() * 100
    avg_days = df["actual_days"].mean()

    region_df = tv2_res["region_df"]
    carrier_df = tv2_res["carrier_df"]
    monthly_df = tv3_res["monthly_df"]
    corr_mat = tv4_res["corr_mat"]

    worst_region = region_df.index[0]
    best_region = region_df.index[-1]
    worst_carrier = carrier_df.index[0]
    best_carrier = carrier_df.index[-1]
    peak_month = int(monthly_df.loc[monthly_df["ty_le_tre"].idxmax(), "order_month"])
    peak_month_rate = monthly_df["ty_le_tre"].max()
    sched_corr = corr_mat.loc["scheduled_days", "is_late"]

    report_lines = [
        "=== TỔNG HỢP INSIGHTS & ĐỀ XUẤT CẢI THIỆN DỰA TRÊN SỐ LIỆU ===",
        f"1. Toàn hệ thống ({total:,} đơn): Tỷ lệ giao trễ {late_rate:.2f}%, thời gian giao TB {avg_days:.2f} ngày.",
        f"2. Phương thức giao: {worst_carrier} trễ cao nhất ({carrier_df.loc[worst_carrier, 'ty_le_tre_%']:.2f}%), "
        f"{best_carrier} ổn định nhất ({carrier_df.loc[best_carrier, 'ty_le_tre_%']:.2f}%).",
        f"3. Khu vực: {worst_region} trễ cao nhất ({region_df.loc[worst_region, 'ty_le_tre_%']:.2f}%), "
        f"{best_region} thấp nhất ({region_df.loc[best_region, 'ty_le_tre_%']:.2f}%).",
        f"4. Thời điểm: Cao điểm giao trễ rơi vào Tháng {peak_month} ({peak_month_rate:.2f}%).",
        f"5. Nguyên nhân gốc rễ: scheduled_days tương quan nghịch (r = {sched_corr:.3f}) -> cam kết thời gian quá ngắn gây vỡ SLA.",
        "",
        "ĐỀ XUẤT CẢI THIỆN:",
        f"- Điều chỉnh tăng SLA (scheduled_days) cho gói {worst_carrier} khớp thời gian thực tế ({carrier_df.loc[worst_carrier, 'tg_giao_tb']:.2f} ngày).",
        f"- Khuyến khích chuyển đơn không gấp sang {best_carrier} (chỉ trễ {carrier_df.loc[best_carrier, 'ty_le_tre_%']:.2f}%).",
        f"- Tối ưu đối tác chặng cuối tại {worst_region} và các vùng có lượng đơn lớn như Western Europe.",
    ]
    report_text = "\n".join(report_lines)
    (output_dir / "tv5_insights_recommendations.txt").write_text(report_text, encoding="utf-8")
    print("\n" + report_text)
