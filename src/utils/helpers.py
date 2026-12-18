import os
import pandas as pd


def load_dataset(file_path: str) -> pd.DataFrame:
    """Load dataset from CSV file path."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    return pd.read_csv(file_path)


def format_currency(amount: float) -> str:
    """Format float into Indian Rupee (INR) currency string (e.g. ₹12,50,000)."""
    if pd.isna(amount):
        return "₹0"
    value = int(round(float(amount)))
    sign = "-" if value < 0 else ""
    digits = str(abs(value))
    if len(digits) <= 3:
        return f"{sign}₹{digits}"

    last_three = digits[-3:]
    rest = digits[:-3]
    groups = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    formatted_rest = ",".join(reversed(groups))
    return f"{sign}₹{formatted_rest},{last_three}"
