# Customer Behavior Analysis (RFM & Cohort Retention)

Modular Python analytics project combining **RFM (Recency, Frequency, Monetary) segmentation**, **90-day churn tracking**, and **monthly cohort retention** on retail transaction data.

## Key Results (250 Customers, 1,335 Orders)
| Segment | Customers |
| :--- | ---: |
| Champions | 94 |
| Hibernating / Churn | 81 |
| At-Risk Repeaters | 48 |
| Loyal Customers | 27 |

* **Churned share (>90 days since last order):** **65.6%**
* **Retention focus:** 129 customers sit across **Hibernating / Churn** (81) and **At-Risk Repeaters** (48), making targeted win-back flows more practical than blanket discounts.

## Project Structure
```text
customer-behavior-analysis/
├── data/
│   ├── raw/retail_transactions.csv
│   └── processed/                  # Generated CSVs and PNG charts
├── src/
│   ├── __init__.py
│   ├── generate_sample_data.py     # Deterministic synthetic data generator
│   ├── analysis.py                 # RFM scoring, churn flags, cohort retention
│   └── visualize.py                # Matplotlib segment & cohort heatmap charts
├── tests/
│   └── test_analysis.py            # End-to-end unit tests
├── .gitignore
└── README.md
