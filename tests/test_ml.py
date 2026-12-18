import unittest
import numpy as np
from src.ml.evaluator import evaluate_regression

class TestMLEvaluator(unittest.TestCase):
    def test_evaluate_regression(self):
        y_true = np.array([100000, 120000, 150000, 90000])
        y_pred = np.array([102000, 118000, 149000, 91000])

        metrics = evaluate_regression(y_true, y_pred)
        self.assertIn("r2_score", metrics)
        self.assertIn("mae", metrics)
        self.assertIn("rmse", metrics)
        self.assertGreater(metrics["r2_score"], 0.90)

if __name__ == "__main__":
    unittest.main()
