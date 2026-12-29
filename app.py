
import pandas as pd
import streamlit as st

from forecast import backtest, moving_average_forecast, reorder_table, sample_data

# Set up the Streamlit page.
st.set_page_config(page_title="IslandOps AI", layout="wide")
st.title("IslandOps AI")
st.write("See what to reorder before a storm or ferry delay cuts off your deliveries.")

# Allow users to upload sales and inventory files.
col_a, col_b = st.columns(2)
sales_file = col_a.file_uploader("Sales history (CSV with Date, Product, Units_Sold)", type=["csv"])
stock_file = col_b.file_uploader("Stock levels (CSV with Product, Current_Stock, Lead_Time_Days)", type=["csv"])
use_sample = st.checkbox("No files? Use the built-in sample (made-up data)", value=True)

# Read uploaded files or use the built-in sample.
if sales_file is not None and stock_file is not None:
    try:
        sales = pd.read_csv(sales_file)
        stock = pd.read_csv(stock_file)
    except Exception as error:
        st.error(f"A file could not be read: {error}. Check that both are valid CSV files.")
        st.stop()

    # Check that uploaded files contain the required columns.
    needed_sales = {"Date", "Product", "Units_Sold"}
    needed_stock = {"Product", "Current_Stock", "Lead_Time_Days"}

    if not needed_sales.issubset(sales.columns):
        st.error(f"The sales file needs these columns: {', '.join(sorted(needed_sales))}.")
        st.stop()

    if not needed_stock.issubset(stock.columns):
        st.error(f"The stock file needs these columns: {', '.join(sorted(needed_stock))}.")
        st.stop()

    source = "your files"

elif use_sample:
    # Generate fictional sales and inventory data.
    sales, stock = sample_data()
    source = "built-in sample"

else:
    st.info("Upload both files, or tick the sample box, to begin.")
    st.stop()

# Clean and validate the sales dates.
sales["Date"] = pd.to_datetime(sales["Date"], errors="coerce")
sales = sales.dropna(subset=["Date"])

if sales.empty:
    st.error("No readable dates were found in the sales file.")
    st.stop()

st.caption(f"Using: {source}. Sales from {sales['Date'].min().date()} to {sales['Date'].max().date()}.")

# Let users adjust the disruption scenario.
with st.sidebar:
    st.header("Disruption scenario")
    delay_days = st.slider("Extra delivery delay (storm or ferry cancellation), days", 0, 7, 0)
    uplift = st.slider("Extra demand before a storm, %", 0, 100, 0)
    st.caption("Ask shop owners how much busier they get before a storm, and use their number.")
    safety_days = st.slider("Safety stock, days of sales", 0, 5, 2)

# Generate a forecast using the most recent 7 days of sales.
forecast = moving_average_forecast(sales)

# Calculate reorder recommendations using the forecast and inventory.
table = reorder_table(
    forecast,
    stock,
    delay_days=delay_days,
    safety_days=safety_days,
    demand_uplift_pct=uplift
)

at_risk = table[table["Runs_Out_Before_Delivery"]]

# Display the main inventory summary.
left, middle, right = st.columns(3)
left.metric("Products tracked", len(table))
middle.metric("May run out before delivery", len(at_risk))
right.metric("Units to reorder", int(table["Reorder_Qty"].sum()))

# Warn the user about products that may run out before delivery.
if at_risk.empty:
    st.success("No product is expected to run out before the next delivery.")
else:
    st.warning("May run out before the next delivery: " + ", ".join(at_risk["Product"]))

# Display the recommended order list.
st.subheader("What to order")

show = table.rename(columns={
    "Current_Stock": "In stock",
    "Lead_Time_Days": "Delivery time (days)",
    "Avg_Daily_Forecast": "Expected sales per day",
    "Days_To_Cover": "Days to cover",
    "Expected_Demand": "Expected demand",
    "Reorder_Qty": "Order this many",
    "Runs_Out_Before_Delivery": "Runs out first?"
})

st.dataframe(show, hide_index=True)

# Allow users to download the recommended order list.
st.download_button(
    "Download order list (CSV)",
    show.to_csv(index=False).encode("utf-8"),
    "order_list.csv",
    "text/csv"
)

# Display sales history for the last 30 days.
st.subheader("Sales, last 30 days")

daily = sales.pivot_table(
    index="Date",
    columns="Product",
    values="Units_Sold",
    aggfunc="sum"
).sort_index()

st.line_chart(daily.tail(30))

# Compare the accuracy of the 7-day average with yesterday's sales.
st.subheader("How accurate is the forecast?")

error_moving, error_naive = backtest(sales)

if error_moving is None:
    st.info("At least 21 days of sales are needed to test the forecast.")
else:
    st.write(
        f"Average miss, 7-day average: {error_moving:.1f} units per product per day. "
        f"Average miss, just repeating yesterday: {error_naive:.1f}."
    )

    if error_moving < error_naive:
        st.success("The 7-day average beats repeating yesterday's sales on the last 14 days.")
    else:
        st.warning(
            "The 7-day average did not beat repeating yesterday's sales. "
            "Treat the numbers with care."
        )
# Remind users that forecasts are estimates, not guarantees.
st.caption("This is a simple average, not a promise. Compare it with what your shop really sells.")