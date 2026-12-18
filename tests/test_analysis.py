from pathlib import Path
import tempfile
import unittest

from src.analysis import compute_cohort_retention, compute_rfm_and_churn, load_transactions
from src.generate_sample_data import generate_transactions


class TestCustomerBehaviorAnalysis(unittest.TestCase):
    def test_end_to_end_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            raw_path = Path(tmp) / "tx.csv"
            generate_transactions(raw_path)
            df = load_transactions(raw_path)
            rfm = compute_rfm_and_churn(df, churn_threshold_days=90)
            retention = compute_cohort_retention(df)

            self.assertEqual(rfm["customer_id"].nunique(), len(rfm))
            self.assertIn("segment", rfm.columns)
            self.assertIn("is_churned", rfm.columns)
            self.assertTrue((retention["retention_rate"].between(0, 1)).all())


if __name__ == "__main__":
    unittest.main()