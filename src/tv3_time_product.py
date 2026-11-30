"""
Thành viên 3 (Trần Công Minh Hoàng - 049207013496):
Phân tích nguyên nhân giao trễ theo Thời điểm & Loại hàng.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


COLOR_PRIMARY = "#2E86AB"
COLOR_ACCENT = "#E63946"


def run_tv3(df: pd.DataFrame, output_dir: Path) -> dict:
    """Chạy phân tích TV3, lưu bảng & biểu đồ vào output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    overall_late = df["is_late"].mean() * 100

    monthly_df = (
        df.groupby("order_month", as_index=False)
        .agg(so_don=("is_late", "count"), ty_le_tre=("is_late", lambda s: s.mean() * 100), tg_giao_tb=("actual_days", "mean"))
        .sort_values("order_month").round(2)
    )
    cat_df = (
        df.groupby("product_category", as_index=False)
        .agg(so_don=("is_late", "count"), ty_le_tre=("is_late", lambda s: s.mean() * 100), tg_giao_tb=("actual_days", "mean"))
        .sort_values("so_don", ascending=False).head(12).round(2)
    )

    monthly_df.to_csv(output_dir / "tv3_monthly_summary.csv", index=False, encoding="utf-8-sig")
    cat_df.to_csv(output_dir / "tv3_top12_categories.csv", index=False, encoding="utf-8-sig")

    # Biểu đồ 1: Xu hướng theo tháng
    fig, ax1 = plt.subplots(figsize=(11, 4.4))
    ax1.plot(monthly_df["order_month"], monthly_df["ty_le_tre"], marker="o", color=COLOR_ACCENT, lw=2.2, label="Tỷ lệ trễ (%)")
    ax1.axhline(overall_late, color=COLOR_ACCENT, ls="--", alpha=0.5, label=f"TB trễ: {overall_late:.1f}%")
    ax1.set_xticks(monthly_df["order_month"])
    ax1.set_ylim(45, 62)
    ax1.set_xlabel("Tháng đặt hàng")
    ax1.set_ylabel("Tỷ lệ giao trễ (%)", color=COLOR_ACCENT)

    ax2 = ax1.twinx()
    ax2.bar(monthly_df["order_month"], monthly_df["tg_giao_tb"], alpha=0.25, color=COLOR_PRIMARY, label="TG giao TB (ngày)")
    ax2.set_ylim(0, 5)
    ax2.set_ylabel("Thời gian giao TB (ngày)", color=COLOR_PRIMARY)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=8)
    ax1.set_title("Xu hướng tỷ lệ giao trễ và thời gian giao TB theo tháng", fontweight="bold")
    plt.tight_layout()
    plt.savefig(output_dir / "tv3_monthly_trend.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Biểu đồ 2: Heatmap Top 12 Loại hàng x Tháng
    top_cats = cat_df["product_category"].tolist()
    pivot_mc = (
        df[df["product_category"].isin(top_cats)]
        .pivot_table(index="product_category", columns="order_month", values="is_late", aggfunc=lambda s: s.mean() * 100)
        .round(1)
    )
    fig, ax = plt.subplots(figsize=(11, 5.2))
    im = ax.imshow(pivot_mc.values, cmap="YlOrRd", aspect="auto")
    ax.set_xticks(np.arange(len(pivot_mc.columns)))
    ax.set_xticklabels([f"T{m}" for m in pivot_mc.columns])
    ax.set_yticks(np.arange(len(pivot_mc.index)))
    ax.set_yticklabels(pivot_mc.index, fontsize=8.5)
    for i in range(len(pivot_mc.index)):
        for j in range(len(pivot_mc.columns)):
            val = pivot_mc.iloc[i, j]
            if pd.notna(val):
                ax.text(j, i, f"{val:.1f}%", ha="center", va="center",
                        color="white" if val > pivot_mc.values.mean() + 3 else "black", fontsize=7.5)
    fig.colorbar(im, ax=ax, label="Tỷ lệ giao trễ (%)")
    ax.set_title("Heatmap tỷ lệ giao trễ (%): Top 12 Loại hàng × Tháng", fontweight="bold")
    plt.tight_layout()
    plt.savefig(output_dir / "tv3_heatmap_month_category.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    print("\n=== XU HƯỚNG THEO THÁNG ===")
    print(monthly_df.to_string(index=False))
    print("\n=== TOP 12 LOẠI HÀNG PHỔ BIẾN NHẤT ===")
    print(cat_df.to_string(index=False))
    return {"monthly_df": monthly_df, "cat_df": cat_df}
