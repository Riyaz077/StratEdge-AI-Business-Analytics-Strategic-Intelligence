from src.analytics.kpis import summary, find_col, numeric, grouped_metric
def generate_recommendations(df):
    s=summary(df); out=[]
    rev=numeric(df,"revenue"); cost=numeric(df,"cost")
    if rev is not None and cost is not None and rev.sum()>0:
        margin=(rev.sum()-cost.sum())/rev.sum()*100
        if margin<20:
            out.append({"issue":"Margin pressure","evidence":f"Calculated gross margin is {margin:.1f}% on the active dataset.",
             "kpi":"Gross margin","action":"Review high-cost products, discount depth, and supplier terms.",
             "priority":"High" if margin<10 else "Medium","impact":"Potential margin protection; savings are not quantified."})
    date=find_col(df,"date")
    if date and rev is not None:
        d=__import__("pandas").to_datetime(df[date],errors="coerce")
        tmp=__import__("pandas").DataFrame({"month":d.dt.to_period("M"),"revenue":rev}).dropna().groupby("month").revenue.sum()
        if len(tmp)>=4 and tmp.iloc[-1]<tmp.iloc[-2]:
            change=(tmp.iloc[-1]/tmp.iloc[-2]-1)*100 if tmp.iloc[-2] else 0
            out.append({"issue":"Recent revenue decline","evidence":f"Latest month is {change:.1f}% versus the preceding month.",
             "kpi":"Monthly revenue","action":"Investigate region, product, and channel contributions to the decline.",
             "priority":"High","impact":"Diagnostic opportunity; no outcome is guaranteed."})
    cat=find_col(df,"category")
    if cat and rev is not None:
        g=grouped_metric(df,"category","revenue")
        if g is not None and len(g)>1:
            out.append({"issue":"Revenue concentration","evidence":f"Top category, {g.iloc[0]['group']}, contributes {g.iloc[0]['metric']/rev.sum()*100:.1f}% of recorded revenue.",
             "kpi":"Category revenue share","action":"Assess concentration exposure and identify adjacent growth categories.",
             "priority":"Medium","impact":"Portfolio diversification opportunity; not a forecast."})
    if not out:
        out.append({"issue":"No rule-based alerts detected","evidence":"Available mapped fields did not trigger the current recommendation rules.",
          "kpi":"Data coverage","action":"Review schema mapping and add revenue, cost, date, customer, or category fields for deeper insights.",
          "priority":"Low","impact":"Improves analytical coverage."})
    return out
