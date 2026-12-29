"""Makes made-up sales and stock files. Run: python make_sales_data.py"""
import os

from forecast import sample_data

os.makedirs("samples", exist_ok=True)
sales, stock = sample_data()
sales.to_csv("samples/sales_history.csv", index=False)
stock.to_csv("samples/stock.csv", index=False)
print("Saved samples/sales_history.csv and samples/stock.csv")
