import numpy as np
import pandas as pd

def build_sample_data(n=2400, seed=42):
    rng = np.random.default_rng(seed)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=730, freq="D")
    order_dates = rng.choice(dates, n)
    regions = np.array(["North", "South", "East", "West", "Central"])
    categories = np.array(["Technology", "Home", "Fashion", "Beauty", "Sports"])
    segments = np.array(["Consumer", "Corporate", "Small Business"])
    products = [f"SKU-{i:03d}" for i in range(1, 31)]
    customers = [f"C-{i:05d}" for i in range(1, 601)]
    qty = rng.integers(1, 8, n)
    price = rng.uniform(18, 420, n).round(2)
    cost_rate = rng.uniform(.42, .78, n)
    discount = rng.choice([0, .05, .10, .15, .20], n, p=[.35,.2,.2,.15,.1])
    revenue = (qty * price * (1-discount)).round(2)
    cost = (qty * price * cost_rate).round(2)
    df = pd.DataFrame({
        "order_id":[f"ORD-{i:06d}" for i in range(n)],
        "transaction_id":[f"TX-{i:06d}" for i in range(n)],
        "customer_id":rng.choice(customers,n),
        "product_id":rng.choice(products,n),
        "order_date":pd.to_datetime(order_dates),
        "region":rng.choice(regions,n,p=[.22,.27,.16,.2,.15]),
        "country":rng.choice(["India","UAE","Singapore"],n,p=[.78,.12,.10]),
        "product_category":rng.choice(categories,n),
        "customer_segment":rng.choice(segments,n,p=[.62,.23,.15]),
        "quantity":qty,
        "unit_price":price,
        "discount":discount,
        "revenue":revenue,
        "cost":cost,
        "profit":(revenue-cost).round(2),
        "marketing_channel":rng.choice(["Organic","Paid Search","Social","Email","Partner"],n),
        "campaign_cost":rng.uniform(2,75,n).round(2),
        "salesperson":rng.choice(["A. Kumar","S. Patel","M. Thomas","R. Singh","N. Das"],n),
        "delivery_days":rng.integers(1,13,n),
        "inventory":rng.integers(0,350,n)
    })
    # Mild seasonality and coherent target table.
    df["revenue"] = (df["revenue"] * (1 + .08*np.sin(2*np.pi*pd.to_datetime(df.order_date).dt.dayofyear/365))).round(2)
    df["profit"] = (df["revenue"] - df["cost"]).round(2)
    return df

def related_samples(seed=42):
    rng=np.random.default_rng(seed)
    customers=pd.DataFrame({"customer_id":[f"C-{i:05d}" for i in range(1,601)],
      "customer_segment":rng.choice(["Consumer","Corporate","Small Business"],600),
      "signup_date":pd.date_range("2022-01-01",periods=600,freq="2D"),
      "region":rng.choice(["North","South","East","West","Central"],600)})
    products=pd.DataFrame({"product_id":[f"SKU-{i:03d}" for i in range(1,31)],
      "product_category":rng.choice(["Technology","Home","Fashion","Beauty","Sports"],30),
      "unit_cost":rng.uniform(8,240,30).round(2),"list_price":rng.uniform(20,450,30).round(2)})
    return {"customers":customers,"products":products}
