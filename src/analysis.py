from pathlib import Path
import pandas as pd


def load_transactions(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["revenue"] = df["quantity"] * df["unit_price"]
    df = df.dropna(subset=["customer_id", "order_date", "revenue"])
    df = df[df["revenue"] > 0].copy()
    return df


def compute_rfm_and_churn(df: pd.DataFrame, churn_threshold_days: int = 90) -> pd.DataFrame:
    snapshot_date = df["order_date"].max() + pd.Timedelta(days=1)

    rfm = (
        df.groupby("customer_id", as_index=False)
        .agg(
            last_order_date=("order_date", "max"),
            first_order_date=("order_date", "min"),
            frequency=("order_id", "nunique"),
            monetary=("revenue", "sum"),
        )
    )
    rfm["recency_days"] = (snapshot_date - rfm["last_order_date"]).dt.days
    rfm["tenure_days"] = (rfm["last_order_date"] - rfm["first_order_date"]).dt.days

    rfm["r_score"] = pd.qcut(rfm["recency_days"], q=4, labels=[4, 3, 2, 1]).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), q=4, labels=[1, 2, 3, 4]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), q=4, labels=[1, 2, 3, 4]).astype(int)
    rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

    def segment_row(row: pd.Series) -> str:
        if row["r_score"] >= 3 and row["f_score"] >= 3 and row["m_score"] >= 3:
            return "Champions"
        if row["f_score"] >= 3 and row["r_score"] >= 2:
            return "Loyal Customers"
        if row["r_score"] <= 2 and row["f_score"] >= 2:
            return "At-Risk Repeaters"
        if row["r_score"] == 4 and row["f_score"] == 1:
            return "New / Promising"
        return "Hibernating / Churn"

    rfm["segment"] = rfm.apply(segment_row, axis=1)
    rfm["is_churned"] = rfm["recency_days"] > churn_threshold_days
    return rfm.sort_values("monetary", ascending=False).reset_index(drop=True)


def compute_cohort_retention(df: pd.DataFrame) -> pd.DataFrame:
    work = df.copy()
    work["order_month"] = work["order_date"].dt.to_period("M")
    work["cohort_month"] = work.groupby("customer_id")["order_date"].transform("min").dt.to_period("M")

    cohort_counts = (
        work.groupby(["cohort_month", "order_month"])["customer_id"]
        .nunique()
        .reset_index(name="active_customers")
    )
    cohort_sizes = (
        cohort_counts[cohort_counts["cohort_month"] == cohort_counts["order_month"]][
            ["cohort_month", "active_customers"]
        ].rename(columns={"active_customers": "cohort_size"})
    )
    retention = cohort_counts.merge(cohort_sizes, on="cohort_month", how="left")
    retention["month_index"] = (retention["order_month"] - retention["cohort_month"]).apply(lambda x: x.n)
    retention["retention_rate"] = (retention["active_customers"] / retention["cohort_size"]).round(3)
    return retention


def run_analysis(raw_csv: Path, processed_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    processed_dir.mkdir(parents=True, exist_ok=True)
    df = load_transactions(raw_csv)
    rfm_df = compute_rfm_and_churn(df)
    retention_df = compute_cohort_retention(df)

    rfm_df.to_csv(processed_dir / "customer_rfm_churn.csv", index=False)
    retention_df.to_csv(processed_dir / "cohort_retention.csv", index=False)
    return rfm_df, retention_df


if __name__ == "__main__":
    rfm, retention = run_analysis(
        Path("data/raw/retail_transactions.csv"),
        Path("data/processed"),
    )
    print(rfm["segment"].value_counts())
    print("Churned share:", round(rfm["is_churned"].mean(), 3))

    