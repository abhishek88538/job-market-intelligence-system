import os
import pandas as pd

def load_dataset(file_path: str) -> pd.DataFrame:
    """Load dataset from CSV file path."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    return pd.read_csv(file_path)

def format_currency(amount: float) -> str:
    """Format float into USD currency string."""
    return f"${amount:,.0f}"
