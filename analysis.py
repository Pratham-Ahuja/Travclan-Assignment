import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

plt.style.use('ggplot')

########################################
# LOAD DATA
########################################

df = pd.read_csv(
    "hotel_bookings.csv",
    keep_default_na=False
)

########################################
# DATE CONVERSION
########################################

date_cols = [
    'customer_signup_date',
    'booking_date',
    'checkin_date',
    'checkout_date',
    'review_date'
]

for col in date_cols:
    df[col] = pd.to_datetime(df[col], errors='coerce')

########################################
# SECTION 1
########################################

print("\n===== SECTION 1 =====")

# C1
zero_rooms = df[df['num_rooms'] == 0]

print("\nC1")
print("Zero room bookings:", len(zero_rooms))

# C2
booking_before_signup = df[
    df['booking_date'] < df['customer_signup_date']
]

print("\nC2")
print("Booking before signup:", len(booking_before_signup))

# C3

print("\nC3")
missing_reviews = (
    df.groupby('booking_status')['review_rating']
    .apply(lambda x: x.isna().mean() * 100)
)

print(missing_reviews)

########################################
# ONLY COMPLETED BOOKINGS
########################################

completed = df[
    df['booking_status'] == "Completed"
].copy()

########################################
# VIP DEFINITION 1
# TOTAL SPEND
########################################

spend = (
    completed.groupby('customer_id')['total_amount']
    .sum()
)

vip_spend = set(
    spend[
        spend >= spend.quantile(0.9)
    ].index
)

########################################
# VIP DEFINITION 2
# BOOKING FREQUENCY
########################################

freq = (
    completed.groupby('customer_id')['booking_id']
    .count()
)

vip_freq = set(
    freq[
        freq >= freq.quantile(0.9)
    ].index
)

########################################
# VIP DEFINITION 3
# LTV RATE
########################################

signup = (
    completed.groupby('customer_id')['customer_signup_date']
    .min()
)

months = (
    pd.Timestamp.today() - signup
).dt.days / 30

ltv_rate = spend / months

vip_ltv = set(
    ltv_rate[
        ltv_rate >= ltv_rate.quantile(0.9)
    ].index
)

########################################
# OVERLAP
########################################

all_three = len(
    vip_spend & vip_freq & vip_ltv
)

exact_two = len(
(
(vip_spend & vip_freq)
|
(vip_spend & vip_ltv)
|
(vip_freq & vip_ltv)
)
-
(vip_spend & vip_freq & vip_ltv)
)

only_one = len(
(vip_spend | vip_freq | vip_ltv)
-
(
(vip_spend & vip_freq)
|
(vip_spend & vip_ltv)
|
(vip_freq & vip_ltv)
)
)

print("\n===== VIP OVERLAP =====")

print("All three:", all_three)
print("Exactly two:", exact_two)
print("Only one:", only_one)

########################################
# VIP ANALYSIS
########################################

completed['VIP'] = completed[
    'customer_id'
].isin(vip_spend)

########################################
# REVENUE SHARE
########################################

revenue = completed.groupby(
    'VIP'
)['total_amount'].sum()

print("\n===== REVENUE =====")
print(revenue)

########################################
# CANCELLATION RATE
########################################

status = df.copy()

status['VIP'] = status[
    'customer_id'
].isin(vip_spend)

status['Cancelled'] = (
    status['booking_status'] != "Completed"
)

cancel_rate = (
    status.groupby('VIP')['Cancelled']
    .mean() * 100
)

print("\n===== CANCELLATION RATE =====")
print(cancel_rate)

########################################
# DISCOUNT INTENSITY
########################################

discount = (
    status.groupby('VIP')['discount_amount']
    .mean()
)

print("\n===== DISCOUNT INTENSITY =====")
print(discount)

########################################
# CHART
########################################

comparison = pd.DataFrame({

    'Metric': [
        'Cancellation Rate',
        'Avg Discount'
    ],

    'VIP': [
        cancel_rate[True],
        discount[True]
    ],

    'Non-VIP': [
        cancel_rate[False],
        discount[False]
    ]

})

comparison.set_index(
    'Metric'
).plot(
    kind='bar'
)

plt.title("VIP vs Non-VIP")

plt.tight_layout()

plt.savefig(
    "charts/vip_comparison.png"
)

plt.show()

########################################
# EXPORT
########################################

comparison.to_csv(
    "outputs/vip_summary.csv",
    index=False
)

print("\nDone Successfully")

from upsetplot import from_contents, UpSet

vip_sets = {
    'Spend': list(vip_spend),
    'Frequency': list(vip_freq),
    'LTV Rate': list(vip_ltv)
}

data = from_contents(vip_sets)

upset = UpSet(data)

upset.plot()

plt.savefig(
    "charts/vip_overlap.png"
)

plt.show()