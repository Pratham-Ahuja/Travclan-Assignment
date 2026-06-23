import pandas as pd
import requests
import matplotlib.pyplot as plt

########################################
# LOAD DATA
########################################

df = pd.read_csv(
    "hotel_bookings.csv",
    keep_default_na=False
)

########################################
# ONLY REALIZED REVENUE
########################################

df = df[
    df['booking_status'] == "Completed"
].copy()

########################################
# DATE PROCESSING
########################################

df['booking_date'] = pd.to_datetime(
    df['booking_date']
)

df['month'] = (
    df['booking_date']
    .dt.to_period('M')
    .astype(str)
)

########################################
# MONTHLY REVENUE
########################################

monthly_revenue = (
    df.groupby('month')['total_amount']
    .sum()
    .reset_index()
)

########################################
# GET HISTORICAL USD RATES
########################################

usd_rates = []

for month in monthly_revenue['month']:

    # Example: 2024-06 → 2024-06-01
    date = month + "-01"

    url = (
        f"https://api.frankfurter.app/"
        f"{date}?base=INR&symbols=USD"
    )

    try:

        response = requests.get(
            url,
            timeout=5
        )

        data = response.json()

        rate = data['rates']['USD']

    except Exception as e:

        print(
            f"Failed for {date}"
        )

        print(e)

        # fallback value
        rate = None

    usd_rates.append(rate)

########################################
# MERGE FX DATA
########################################

monthly_revenue['USD_rate'] = usd_rates

########################################
# CONVERT REVENUE TO USD
########################################

monthly_revenue['Revenue_USD'] = (
    monthly_revenue['total_amount']
    *
    monthly_revenue['USD_rate']
)

########################################
# SAVE OUTPUT
########################################

monthly_revenue.to_csv(
    "outputs/monthly_revenue.csv",
    index=False
)

########################################
# PLOT
########################################

plt.figure(figsize=(10,5))

plt.plot(
    monthly_revenue['month'],
    monthly_revenue['Revenue_USD'],
    marker='o'
)

plt.xticks(rotation=45)

plt.xlabel("Month")

plt.ylabel("Revenue (USD)")

plt.title(
    "Monthly Revenue Trend (USD)"
)

plt.tight_layout()

plt.savefig(
    "charts/fx_trend.png"
)

plt.show()

########################################
# INSIGHT
########################################

max_month = monthly_revenue.loc[
    monthly_revenue['Revenue_USD'].idxmax()
]

print("\n===== INSIGHT =====")

print(
    f"Highest USD revenue month: "
    f"{max_month['month']}"
)

print(
    f"Revenue: ${max_month['Revenue_USD']:.2f}"
)

print("\nDone Successfully.")