from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def plot_segments_and_churn(rfm_df: pd.DataFrame, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    counts = rfm_df["segment"].value_counts().sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    counts.plot(kind="barh", ax=ax, color="#2563EB")
    ax.set_title("Customer Segments (RFM)")
    ax.set_xlabel("Customers")
    ax.set_ylabel("")
    plt.tight_layout()

    out_path = output_dir / "rfm_segments.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def plot_cohort_heatmap(retention_df: pd.DataFrame, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    pivot = retention_df.pivot(
        index="cohort_month",
        columns="month_index",
        values="retention_rate",
    ).fillna(0)

    fig, ax = plt.subplots(figsize=(9, 5))
    im = ax.imshow(pivot.values, aspect="auto", cmap="Blues", vmin=0, vmax=1)
    ax.set_title("Monthly Cohort Retention Rate")
    ax.set_xlabel("Months Since First Order")
    ax.set_ylabel("Cohort Month")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels([str(c) for c in pivot.columns])
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels([str(i) for i in pivot.index])
    fig.colorbar(im, ax=ax, label="Retention Rate")
    plt.tight_layout()

    out_path = output_dir / "cohort_retention_heatmap.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    processed = Path("data/processed")
    rfm = pd.read_csv(processed / "customer_rfm_churn.csv")
    retention = pd.read_csv(processed / "cohort_retention.csv")

    seg_chart = plot_segments_and_churn(rfm, processed)
    cohort_chart = plot_cohort_heatmap(retention, processed)
    print(f"Saved: {seg_chart}")
    print(f"Saved: {cohort_chart}")

    