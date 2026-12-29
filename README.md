# IslandOps AI – Inventory Forecasting & Reorder Planning

**Live App:** [Launch IslandOps AI](https://islandops-ai.streamlit.app/)

IslandOps AI is a Streamlit-based inventory forecasting prototype designed to help small retailers make more informed inventory and replenishment decisions.

The application uses historical sales patterns, current stock levels, and supplier lead times to estimate product demand and identify potential stock shortages.

## Features

- **Sales Forecasting:** Uses a 7-day moving average to estimate daily product demand.
- **Inventory Monitoring:** Displays current stock and identifies products at risk of running out.
- **Reorder Recommendations:** Estimates reorder quantities based on forecast demand, supplier lead times, and safety stock.
- **Scenario Testing:** Interactive controls allow users to explore delivery delays and increased demand.
- **Forecast Evaluation:** Compares moving-average forecasting against a simple previous-day sales baseline.
- **Sample Data Generation:** Generates synthetic sales and inventory datasets for testing.

## Technology Stack

- Python
- Streamlit
- Pandas
- NumPy
- Git & GitHub

## Run Locally

Clone the repository:

```bash
git clone https://github.com/Shukheemoni/IslandOps-AI.git
cd IslandOps-AI
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate sample data:

```bash
python make_sales_data.py
```

Run the application:

```bash
streamlit run app.py
```

## Project Structure

```text
IslandOps-AI/
├── app.py
├── forecast.py
├── make_sales_data.py
├── requirements.txt
├── DECISIONS.md
├── samples/
│   ├── sales_history.csv
│   └── stock.csv
└── .streamlit/
    └── config.toml
```

## Data & Limitations

This prototype currently uses fictional, synthetically generated sales and inventory data. Forecasting results are illustrative and should not be treated as guaranteed demand predictions.

Real-world performance will need to be evaluated using actual retailer data and feedback.

## Project Status

**Prototype – Under Development**

IslandOps AI is being developed iteratively, with a focus on inventory forecasting, replenishment planning, and practical testing for small retailers.

---

**Developer:** [Shukheemoni](https://github.com/Shukheemoni)