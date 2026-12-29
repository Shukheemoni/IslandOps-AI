"""Forecast and reorder logic for IslandOps AI.

The method is deliberately simple: the average of recent daily sales. Its job is
to be easy to explain and to beat a naive guess (yesterday's sales).
"""
# Import NumPy for numerical operations and generating sample data.
# Import Pandas for working with sales and inventory tables.
import numpy as np
import pandas as pd
# Define the sample products and their average daily sales.
PRODUCTS = {
    "Milk 2L": 30,
    "Bread": 25,
    "Eggs dozen": 20,
    "Bottled Water": 15,
    "Batteries AA pack": 3
}

# Generate fictional daily sales and inventory data for the IslandOps demo.
def sample_data(seed=42, days=90, storm_after_day=60):
    """Made-up data. A storm demand bump is added only so the demo has something to show."""
    # Create a random number generator using the selected seed.
    rng = np.random.default_rng(seed)
    # Generate the dates for the sample sales period.
    dates = pd.date_range("2026-10-01", periods=days, freq="D")
    # Create an empty list to store daily sales records.
    rows = []
     # Loop through each date in the sample period.
    for i, date in enumerate(dates):

        # Loop through every product and its average daily sales.
        for name, average in PRODUCTS.items():

            # Increase expected sales by 25% on weekends.
            lift = 1.25 if date.dayofweek >= 5 else 1.0

            # Increase expected sales by 60% before the simulated storm.
            if storm_after_day - 2 <= i <= storm_after_day:
                lift *= 1.6

            # Generate random units sold and save the daily sales record.
            rows.append({"Date": date.date(), "Product": name,
                         "Units_Sold": int(rng.poisson(average * lift))})
        # Convert the generated sales records into a Pandas DataFrame.
    sales = pd.DataFrame(rows)

    # Create an inventory table containing products, current stock, and delivery lead times.
    stock = pd.DataFrame({
        "Product": list(PRODUCTS.keys()),

        # Current number of units available for each product.
        "Current_Stock": [60, 40, 35, 30, 8],

        # Expected number of days until the next delivery arrives.
        "Lead_Time_Days": [3, 2, 3, 4, 7],
    })

    # Return both the sales history and inventory tables.
    return sales, stock


# Calculate the average daily sales for each product over a recent time window.
def moving_average_forecast(sales, window=7):

    # Make a copy so the original sales data is not modified.
    sales = sales.copy()

    # Convert the Date column into Pandas datetime format.
    sales["Date"] = pd.to_datetime(sales["Date"])

    # Calculate the first date of the selected forecasting window.
    start = sales["Date"].max() - pd.Timedelta(days=window - 1)

    # Keep only sales records within the selected recent time window.
    recent = sales[sales["Date"] >= start]

    # Group sales by product, calculate average daily sales,
    # and give the result a descriptive column name.
    return recent.groupby("Product")["Units_Sold"].mean().rename("Avg_Daily_Forecast")


# Calculate how much stock each product needs to avoid running out.
def reorder_table(forecast, stock, delay_days=0, safety_days=2, demand_uplift_pct=0):

    # Match each product's forecast with its inventory information.
    table = stock.set_index("Product").join(forecast)

    # Adjust the forecast if demand is expected to increase.
    # Replace missing forecasts with zero.
    table["Avg_Daily_Forecast"] = table["Avg_Daily_Forecast"].fillna(0) * (1 + demand_uplift_pct / 100)

    # Calculate how many days of stock the shop needs to cover.
    table["Days_To_Cover"] = table["Lead_Time_Days"] + delay_days + safety_days

    # Estimate the total units needed during the coverage period.
    table["Expected_Demand"] = (table["Avg_Daily_Forecast"] * table["Days_To_Cover"]).round()

    # Calculate reorder quantity, never allowing a negative reorder amount.
    table["Reorder_Qty"] = (table["Expected_Demand"] - table["Current_Stock"]).clip(lower=0)

    # Calculate the expected time until delivery arrives.
    arrival = table["Lead_Time_Days"] + delay_days

    # Check whether current stock may run out before delivery arrives.
    table["Runs_Out_Before_Delivery"] = table["Current_Stock"] < table["Avg_Daily_Forecast"] * arrival

    # Round the average daily forecast to one decimal place.
    table["Avg_Daily_Forecast"] = table["Avg_Daily_Forecast"].round(1)

    # Return the final inventory table with Product as a regular column.
    return table.reset_index()


# Test forecast accuracy by comparing two prediction methods.
def backtest(sales, window=7, test_days=14):

    # Make a copy so the original sales data is not modified.
    sales = sales.copy()

    # Convert the Date column into Pandas datetime format.
    sales["Date"] = pd.to_datetime(sales["Date"])

    # Create a table with dates as rows, products as columns,
    # and daily units sold as values.
    daily = sales.pivot_table(index="Date", columns="Product", values="Units_Sold",
                              aggfunc="sum").sort_index()

    # Check whether enough historical data exists for the test.
    if len(daily) < window + test_days:
        return None, None

    # Calculate the moving-average forecast using previous days only.
    moving = daily.rolling(window).mean().shift(1)

    # Create a simple forecast using the previous day's sales.
    naive = daily.shift(1)

    # Select the final days used to evaluate forecast accuracy.
    test = daily.index[-test_days:]

    # Calculate the average absolute error for the moving-average forecast.
    error_moving = (daily.loc[test] - moving.loc[test]).abs().mean().mean()

    # Calculate the average absolute error for the previous-day forecast.
    error_naive = (daily.loc[test] - naive.loc[test]).abs().mean().mean()

    # Return both forecast errors for comparison.
    return float(error_moving), float(error_naive)
