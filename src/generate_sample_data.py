from pathlib import Path
import numpy as np
import pandas as pd


def generate_transactions(output_path: Path, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    customer_ids = [f"CUST-{i:04d}" for i in range(1, 251)]
    categories = ["Beverages", "Household", "Personal Care", "Snacks", "Pantry"]
    reference_date = pd.Timestamp("2026-12-01")

    rows = []
    order_num = 1
    for cust_id in customer_ids:
        # Mix of active repeat buyers, seasonal customers, and lapsed/at-risk buyers
        archetype = rng.choice(["vip", "loyal", "at_risk", "one_time"], p=[0.18, 0.32, 0.30, 0.20])
        if archetype == "vip":
            n_orders = int(rng.integers(8, 18))
            max_days_ago = int(rng.integers(1, 45))
            base_price = rng.uniform(35, 95)
        elif archetype == "loyal":
            n_orders = int(rng.integers(4, 10))
            max_days_ago = int(rng.integers(10, 90))
            base_price = rng.uniform(20, 60)
        elif archetype == "at_risk":
            n_orders = int(rng.integers(2, 6))
            max_days_ago = int(rng.integers(95, 240))
            base_price = rng.uniform(15, 50)
        else:
            n_orders = 1
            max_days_ago = int(rng.integers(30, 300))
            base_price = rng.uniform(10, 40)

        offsets = np.sort(rng.integers(max_days_ago, 365, size=n_orders))[::-1]
        for offset in offsets:
            order_date = reference_date - pd.Timedelta(days=int(offset))
            qty = int(rng.integers(1, 5))
            unit_price = round(float(base_price * rng.uniform(0.8, 1.25)), 2)
            rows.append(
                {
                    "order_id": f"ORD-{order_num:05d}",
                    "customer_id": cust_id,
                    "order_date": order_date.strftime("%Y-%m-%d"),
                    "category": str(rng.choice(categories)),
                    "quantity": qty,
                    "unit_price": unit_price,
                }
            )
            order_num += 1

    df = pd.DataFrame(rows).sort_values("order_date").reset_index(drop=True)
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    out = Path("data/raw/retail_transactions.csv")
    data = generate_transactions(out)
    print(f"Saved {len(data)} rows to {out}")
    