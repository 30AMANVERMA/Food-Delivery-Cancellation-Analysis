#Step1: creating csv file food_delivery_orders.csv
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)

num_rows = 3000

cities = ["Delhi", "Mumbai", "Bangalore", "Hyderabad", "Pune", "Chennai"]
order_statuses = ["Delivered", "Cancelled"]
cancel_reasons = ["Customer", "Restaurant", "Delivery Partner"]
customer_types = ["New", "Repeat"]

data = []

start_date = datetime(2024, 1, 1)

for i in range(1, num_rows + 1):
    order_time = start_date + timedelta(
        days=random.randint(0, 120),
        hours=random.randint(8, 23),
        minutes=random.randint(0, 59)
    )

    delivery_time = random.randint(15, 60)

    status = np.random.choice(
        order_statuses, p=[0.78, 0.22]
    )

    cancel_reason = None
    if status == "Cancelled":
        cancel_reason = np.random.choice(
            cancel_reasons, p=[0.45, 0.30, 0.25]
        )

    order_value = round(random.uniform(150, 1200), 2)

    day_of_week = "Weekend" if order_time.weekday() >= 5 else "Weekday"

    data.append([
        i,
        random.randint(1000, 5000),      # customer_id
        random.randint(200, 600),        # restaurant_id
        random.choice(cities),
        order_time,
        delivery_time,
        order_value,
        status,
        cancel_reason,
        random.choice(customer_types),
        day_of_week
    ])

columns = [
    "order_id",
    "customer_id",
    "restaurant_id",
    "city",
    "order_time",
    "delivery_time",
    "order_value",
    "order_status",
    "cancellation_reason",
    "customer_type",
    "day_of_week"
]

df = pd.DataFrame(data, columns=columns)

# Save CSV
file_path = "food_delivery_orders.csv"
df.to_csv(file_path, index=False)

#Step 2: Load Data
import pandas as pd

df = pd.read_csv("food_delivery_orders.csv")

df.head()

#Step 3: Data Cleaning
import pandas as pd

df = pd.read_csv("food_delivery_orders.csv")

df = df.drop_duplicates()

df['delivery_time'] = df['delivery_time'].fillna(df['delivery_time'].median())
df['order_value'] = df['order_value'].fillna(df['order_value'].median())
df['cancellation_reason'] = df['cancellation_reason'].fillna('Not Cancelled')

df['order_time'] = pd.to_datetime(df['order_time'])

df['day_of_week'] = df['order_time'].dt.day_name()

df['is_cancelled'] = (df['order_status'] == 'Cancelled').astype(int)

df.to_csv("food_delivery_orders_cleaned.csv", index=False)

#Step 4: KPI Calculations
import pandas as pd

df = pd.read_csv("food_delivery_orders_cleaned.csv")

total_orders = len(df)
cancelled_orders = df[df['order_status'] == 'Cancelled'].shape[0]

cancellation_rate = round((cancelled_orders / total_orders) * 100, 2)
avg_delivery_time = round(df['delivery_time'].mean(), 2)
total_revenue = round(df['order_value'].sum(), 2)
revenue_lost = round(df[df['order_status'] == 'Cancelled']['order_value'].sum(), 2)

print("Total Orders:", total_orders)
print("Cancelled Orders:", cancelled_orders)
print("Cancellation Rate (%):", cancellation_rate)
print("Average Delivery Time (min):", avg_delivery_time)
print("Total Revenue (₹):", total_revenue)
print("Revenue Lost (₹):", revenue_lost)

#Step 5: Analysis using SQLite
import pandas as pd
import sqlite3

df = pd.read_csv("food_delivery_orders_cleaned.csv")

conn = sqlite3.connect(":memory:")
df.to_sql("orders", conn, index=False, if_exists="replace")

q1 = """
SELECT
ROUND(
SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
) AS cancellation_rate
FROM orders;
"""

q2 = """
SELECT city,
COUNT(*) AS total_orders,
SUM(CASE WHEN order_status='Cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
ROUND(
SUM(CASE WHEN order_status='Cancelled' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
) AS cancellation_rate
FROM orders
GROUP BY city
ORDER BY cancellation_rate DESC;
"""

q3 = """
SELECT cancellation_reason,
COUNT(*) AS cancelled_orders
FROM orders
WHERE order_status = 'Cancelled'
GROUP BY cancellation_reason;
"""

overall_rate = pd.read_sql(q1, conn)
city_wise = pd.read_sql(q2, conn)
reason_wise = pd.read_sql(q3, conn)

overall_rate.index = ["Overall"]
city_wise.index = range(1, len(city_wise) + 1)
reason_wise.index = range(1, len(reason_wise) + 1)

display(overall_rate.style.set_caption("Overall Cancellation Rate (%)"))
display(city_wise.style.set_caption("City-wise Cancellation Analysis"))
display(reason_wise.style.set_caption("Cancellation Reason Breakdown"))

#Step 6: Exploratory Data Analysis (EDA)
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("food_delivery_orders_cleaned.csv")

plt.figure()
sns.boxplot(x="order_status", y="delivery_time", data=df)
plt.title("Delivery Time vs Order Status")
plt.show()

plt.figure()
sns.histplot(
    data=df[df["order_status"] == "Cancelled"],
    x="delivery_time",
    bins=20
)
plt.title("Delivery Time Distribution for Cancelled Orders")
plt.show()

plt.figure()
cancel_rate = (
    df.groupby("city")["is_cancelled"]
    .mean()
    .mul(100)
    .sort_values(ascending=False)
)
cancel_rate.plot(kind="bar")
plt.ylabel("Cancellation Rate (%)")
plt.title("City-wise Cancellation Rate")
plt.xticks(rotation=45)
plt.show()

#STEP 7: Revenue Loss Analysis
import pandas as pd
import sqlite3

# Load dataset
df = pd.read_csv("food_delivery_orders.csv")
df['order_value'] = df['order_value'].fillna(df['order_value'].median())
df['order_status'] = df['order_status'].fillna('Delivered')

# Connect to SQLite (in-memory database)
conn = sqlite3.connect(':memory:')
df.to_sql('orders', conn, index=False, if_exists='replace')

# SQL query: Revenue loss by city
query = """
SELECT city,
       ROUND(SUM(order_value), 2) AS revenue_lost
FROM orders
WHERE order_status = 'Cancelled'
GROUP BY city
ORDER BY revenue_lost DESC
"""

# Execute query
revenue_loss = pd.read_sql_query(query, conn)
print(revenue_loss.to_string(index=False))

#STEP 8: City-wise Food Delivery Cancellation Dashboard
import pandas as pd
import plotly.express as px

# Load data
df = pd.read_csv("food_delivery_orders.csv")
df['delivery_time'] = df['delivery_time'].fillna(df['delivery_time'].median())
df['order_value'] = df['order_value'].fillna(df['order_value'].median())
df['order_status'] = df['order_status'].fillna('Delivered')
df['cancellation_reason'] = df['cancellation_reason'].fillna('Not Cancelled')
df['order_time'] = pd.to_datetime(df['order_time'])
df['is_cancelled'] = df['order_status'].apply(lambda x: 1 if x=='Cancelled' else 0)

# --- ENTER CITY ---
city_name = input("Enter city name: ").strip()

# Validate city
if city_name != "All" and city_name not in df['city'].unique():
    print(f"Error: '{city_name}' is not a valid city in the dataset!")
else:
    # Filter data
    if city_name == "All":
        dff = df.copy()
    else:
        dff = df[df['city'] == city_name]

    # KPI Cards
    total_orders = len(dff)
    total_cancelled = dff['is_cancelled'].sum()
    cancellation_rate = round(total_cancelled / total_orders * 100, 2) if total_orders > 0 else 0
    revenue_lost = round(dff[dff['is_cancelled']==1]['order_value'].sum(),2)

    print(f"\nCity: {city_name}")
    print(f"Total Orders: {total_orders}")
    print(f"Total Cancelled Orders: {total_cancelled}")
    print(f"Cancellation Rate: {cancellation_rate}%")
    print(f"Revenue Lost: ₹{revenue_lost}\n")

    # City-wise cancellation bar chart
    city_cancel = dff.groupby('city', as_index=False).agg(
        total_orders=('order_value','count'),
        cancelled_orders=('is_cancelled','sum')
    )
    city_cancel['cancellation_rate'] = round(city_cancel['cancelled_orders']/city_cancel['total_orders']*100,2)

    fig1 = px.bar(
        city_cancel.sort_values('cancellation_rate', ascending=False),
        x='city', y='cancellation_rate', text='cancellation_rate',
        title='City-wise Cancellation Rate', color='city'
    )

    # Reduce bar width if only one city
    if len(city_cancel) == 1:
        fig1.update_traces(width=0.3)
    fig1.update_traces(texttemplate='%{text}%', textposition='outside')
    fig1.show()

    # Delivery time vs order status chart
    fig2 = px.box(dff, x='order_status', y='delivery_time',
                  title=f'Delivery Time vs Order Status in {city_name}', color='order_status')
    fig2.show()

    # Reason-wise donut chart
    reason_cancel = dff[dff['is_cancelled']==1].groupby('cancellation_reason', as_index=False).size()
    reason_cancel.rename(columns={'size':'count'}, inplace=True)
    fig3 = px.pie(reason_cancel, values='count', names='cancellation_reason',
                  title=f'Cancellation Reason Distribution in {city_name}', hole=0.4,
                  color_discrete_sequence=px.colors.qualitative.Set2)
    fig3.show()

