from main import load_dataset
from src.analysis_tools import (
    best_selling_product,
    revenue_by_region,
    check_data_quality,
)

df = load_dataset("data/sample_sales.csv")

print("\n=== Best Selling Product ===")
print(best_selling_product(df))

print("\n=== Revenue by Region ===")
print(revenue_by_region(df).to_string(index=False))

print("\n=== Data Quality Check ===")
print(check_data_quality(df))