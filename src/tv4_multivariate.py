"""
Thành viên 4 (Nguyễn Gia Huy - 087207006529):
Phân tích nguyên nhân đa yếu tố & tương quan định lượng.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


COLOR_PRIMARY = "#2E86AB"
COLOR_ACCENT = "#E63946"


def run_tv4(df: pd.DataFrame, output_dir: Path) -> dict:
    """Chạy phân tích TV4, lưu bảng & biểu đồ vào output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    overall_late = df["is_late"].mean() * 100

    df_q = df.copy()
    df_q["quarter_label"] = "Q" + df_q["order_quarter"].astype(str)
    combos = (
        df_q.groupby(["region", "quarter_label", "product_category", "carrier"], as_index=False)
        .agg(
            so_don=("is_late", "count"),
            so_don_tre=("is_late", "sum"),
            ty_le_tre=("is_late", lambda s: s.mean() * 100),
            tg_giao_tb=("actual_days", "mean"),
        )
    )
    valid_combos = combos[combos["so_don"] >= 100].sort_values(["ty_le_tre", "so_don_tre"], ascending=[False, False]).round(2)
    valid_combos["to_hop"] = (
        valid_combos["region"] + " | " + valid_combos["quarter_label"] + " | "
        + valid_combos["product_category"] + " | " + valid_combos["carrier"]
    )
    valid_combos.to_csv(output_dir / "tv4_bottleneck_combinations.csv", index=False, encoding="utf-8-sig")

    num_cols = [c for c in ["shipping_cost", "scheduled_days", "actual_days", "delay_days", "is_late"] if c in df_q.columns]
    corr_mat = df_q[num_cols].corr(method="pearson").round(3)
    corr_mat.to_csv(output_dir / "tv4_correlation_matrix.csv", encoding="utf-8-sig")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))
    im = axes[0].imshow(corr_mat.values, cmap="RdBu_r", vmin=-1, vmax=1)
    axes[0].set_xticks(np.arange(len(corr_mat.columns)))
    axes[0].set_xticklabels(corr_mat.columns, rotation=30, ha="right", fontsize=8.5)
    axes[0].set_yticks(np.arange(len(corr_mat.index)))
    axes[0].set_yticklabels(corr_mat.index, fontsize=8.5)
    for i in range(len(corr_mat.index)):
        for j in range(len(corr_mat.columns)):
            v = corr_mat.iloc[i, j]
            axes[0].text(j, i, f"{v:.2f}", ha="center", va="center",
                         color="white" if abs(v) > 0.5 else "black", fontsize=8)
    fig.colorbar(im, ax=axes[0], fraction=0.046, pad=0.04)
    axes[0].set_title("Ma trận tương quan định lượng (Pearson)", fontweight="bold")

    top10 = valid_combos.head(10).iloc[::-1]
    bars_top = axes[1].barh(top10["to_hop"], top10["ty_le_tre"], color=COLOR_ACCENT)
    axes[1].axvline(overall_late, color=COLOR_PRIMARY, ls="--", label=f"TB: {overall_late:.1f}%")
    axes[1].bar_label(bars_top, fmt="%.1f%%", padding=3, fontsize=8)
    axes[1].set_title("Top 10 điểm nghẽn đa chiều (>= 100 đơn)", fontweight="bold")
    axes[1].set_xlabel("Tỷ lệ giao trễ (%)")
    axes[1].set_xlim(0, 112)
    axes[1].tick_params(axis="y", labelsize=7.5)
    axes[1].legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(output_dir / "tv4_correlation_and_bottlenecks.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    print("\n=== TOP 10 ĐIỂM NGHẼN ĐA CHIỀU (>= 100 ĐƠN) ===")
    print(valid_combos[["to_hop", "so_don", "so_don_tre", "ty_le_tre", "tg_giao_tb"]].head(10).to_string(index=False))
    print("\n=== TƯƠNG QUAN PEARSON VỚI GIAO TRỄ (is_late) ===")
    print(corr_mat["is_late"].sort_values(ascending=False).to_string())
    return {"valid_combos": valid_combos, "corr_mat": corr_mat}
