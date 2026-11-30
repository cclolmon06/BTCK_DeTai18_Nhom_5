"""
Thành viên 2 (Đặng Trần Bảo Lộc - 079207007031):
Phân tích & so sánh hiệu suất theo Khu vực và Phương thức/Đơn vị vận chuyển.
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


COLOR_PRIMARY = "#2E86AB"
COLOR_WARNING = "#F4A261"
COLOR_ACCENT = "#E63946"


def summarize_group(data: pd.DataFrame, group_col: str) -> pd.DataFrame:
    g = data.groupby(group_col)
    out = pd.DataFrame({
        "so_don": g.size(),
        "ty_le_tre_%": g["is_late"].mean() * 100,
        "tg_giao_tb": g["actual_days"].mean(),
        "tg_giao_trung_vi": g["actual_days"].median(),
        "do_lech_chuan": g["actual_days"].std(),
    })
    out["CV"] = out["do_lech_chuan"] / out["tg_giao_tb"]
    return out.sort_values("ty_le_tre_%", ascending=False).round(2)


def run_tv2(df: pd.DataFrame, output_dir: Path) -> dict:
    """Chạy phân tích TV2, lưu bảng & biểu đồ vào output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    overall_late = df["is_late"].mean() * 100
    overall_time = df["actual_days"].mean()

    region_df = summarize_group(df, "region")
    carrier_df = summarize_group(df, "carrier")

    carrier_rank = pd.DataFrame({
        "hang_tre": carrier_df["ty_le_tre_%"].rank(),
        "hang_tg_giao": carrier_df["tg_giao_tb"].rank(),
        "hang_on_dinh_CV": carrier_df["CV"].rank(),
    })
    carrier_rank["diem_tb"] = carrier_rank.mean(axis=1).round(2)
    carrier_rank = carrier_rank.sort_values("diem_tb")

    region_df.to_csv(output_dir / "tv2_region_summary.csv", encoding="utf-8-sig")
    carrier_df.to_csv(output_dir / "tv2_carrier_summary.csv", encoding="utf-8-sig")

    # Biểu đồ 1: Top 12 khu vực & Phương thức vận chuyển
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    r_top12 = region_df.head(12).sort_values("ty_le_tre_%")
    bars_r = axes[0].barh(r_top12.index, r_top12["ty_le_tre_%"], color=COLOR_PRIMARY)
    axes[0].axvline(overall_late, color=COLOR_ACCENT, ls="--", label=f"TB hệ thống: {overall_late:.1f}%")
    axes[0].bar_label(bars_r, fmt="%.1f%%", padding=3, fontsize=8)
    axes[0].set_title("Top 12 khu vực có tỷ lệ giao trễ cao nhất", fontweight="bold")
    axes[0].set_xlabel("Tỷ lệ giao trễ (%)")
    axes[0].set_xlim(0, 72)
    axes[0].legend(fontsize=8)

    c_sorted = carrier_df.sort_values("ty_le_tre_%")
    bars_c = axes[1].barh(c_sorted.index, c_sorted["ty_le_tre_%"], color=COLOR_WARNING)
    axes[1].axvline(overall_late, color=COLOR_ACCENT, ls="--", label=f"TB hệ thống: {overall_late:.1f}%")
    axes[1].bar_label(bars_c, fmt="%.1f%%", padding=3, fontsize=9)
    axes[1].set_title("Tỷ lệ giao trễ theo phương thức vận chuyển", fontweight="bold")
    axes[1].set_xlabel("Tỷ lệ giao trễ (%)")
    axes[1].set_xlim(0, 112)
    axes[1].legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(output_dir / "tv2_region_carrier_late_rate.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Biểu đồ 2: Boxplot phân phối thời gian giao
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    r_order = region_df.head(10).index
    axes[0].boxplot([df.loc[df["region"] == k, "actual_days"] for k in r_order], patch_artist=True,
                    boxprops=dict(facecolor="#B6D7A8"), medianprops=dict(color="black"))
    axes[0].set_xticklabels(r_order, rotation=30, ha="right", fontsize=8)
    axes[0].axhline(overall_time, color=COLOR_ACCENT, ls="--", label=f"TB: {overall_time:.2f} ngày")
    axes[0].set_title("Phân phối TG giao tại Top 10 khu vực", fontweight="bold")
    axes[0].set_ylabel("Số ngày giao thực tế")
    axes[0].legend(fontsize=8)

    c_order = df.groupby("carrier")["actual_days"].median().sort_values().index
    axes[1].boxplot([df.loc[df["carrier"] == k, "actual_days"] for k in c_order], patch_artist=True,
                    boxprops=dict(facecolor="#9ECAE9"), medianprops=dict(color="black"))
    axes[1].set_xticklabels(c_order, rotation=20, ha="right")
    axes[1].axhline(overall_time, color=COLOR_ACCENT, ls="--", label=f"TB: {overall_time:.2f} ngày")
    axes[1].set_title("Phân phối TG giao theo phương thức vận chuyển", fontweight="bold")
    axes[1].set_ylabel("Số ngày giao thực tế")
    axes[1].legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(output_dir / "tv2_boxplot_delivery_time.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    print("\n=== TOP 5 KHU VỰC TỶ LỆ TRỄ CAO NHẤT ===")
    print(region_df.head(5).to_string())
    print("\n=== HIỆU SUẤT PHƯƠNG THỨC VẬN CHUYỂN ===")
    print(carrier_df.to_string())
    return {"region_df": region_df, "carrier_df": carrier_df, "carrier_rank": carrier_rank}
