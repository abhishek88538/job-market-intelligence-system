"""
Model Evaluation and Metrics Logging Module.
Calculates Regression Metrics (R2, MAE, RMSE) and Feature Importances.
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

def evaluate_regression(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Calculate R2, MAE, and RMSE metrics."""
    r2 = float(r2_score(y_true, y_pred))
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))

    return {
        "r2_score": round(r2, 4),
        "mae": round(mae, 2),
        "rmse": round(rmse, 2)
    }

def get_feature_importances(model, feature_names: list, top_n: int = 15) -> pd.DataFrame:
    """Extract top feature importances from tree-based models."""
    if hasattr(model, "feature_importances_"):
        importances = model.feature_importances_
        df = pd.DataFrame({"feature": feature_names, "importance": importances})
        df = df.sort_values(by="importance", ascending=False).head(top_n).reset_index(drop=True)
        return df
    return pd.DataFrame()
