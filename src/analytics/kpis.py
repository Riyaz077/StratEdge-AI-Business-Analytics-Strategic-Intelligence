import pandas as pd
import numpy as np

ALIASES={
 "revenue":["revenue","sales","amount","total_amount","net_sales"],
 "cost":["cost","total_cost","cogs","expense","expenses"],
 "profit":["profit","gross_profit","net_profit"],
 "date":["order_date","date","transaction_date","invoice_date","created_at"],
 "customer":["customer_id","customer","client_id"],
 "product":["product_id","product","sku","item"],
 "region":["region","country","state","territory"],
 "quantity":["quantity","qty","units","units_sold"],
 "category":["product_category","category","product_type"],
 "segment":["customer_segment","segment"]
}
def find_col(df, key):
    cols={str(c).strip().lower():c for c in df.columns}
    for alias in ALIASES.get(key,[key]):
        if alias in cols: return cols[alias]
    return None
def numeric(df,key):
    c=find_col(df,key)
    if not c:return None
    return pd.to_numeric(df[c],errors="coerce")
def summary(df):
    rev=numeric(df,"revenue"); cost=numeric(df,"cost"); profit=numeric(df,"profit")
    if profit is None and rev is not None and cost is not None: profit=rev-cost
    cust=find_col(df,"customer"); date=find_col(df,"date")
    result={"records":len(df)}
    if rev is not None:
        result["revenue"]=float(rev.sum()); result["aov"]=float(rev.mean()) if len(rev.dropna()) else 0
    if profit is not None:
        result["profit"]=float(profit.sum())
        result["margin"]=float(profit.sum()/rev.sum()*100) if rev is not None and rev.sum()!=0 else None
    if cust: result["customers"]=int(df[cust].nunique())
    if find_col(df,"product"): result["products"]=int(df[find_col(df,"product")].nunique())
    if date:
        d=pd.to_datetime(df[date],errors="coerce")
        if d.notna().any():
            result["period_start"]=str(d.min().date()); result["period_end"]=str(d.max().date())
            if rev is not None:
                tmp=pd.DataFrame({"date":d,"revenue":rev}).dropna().set_index("date").resample("MS").revenue.sum()
                result["monthly"]=tmp.rename_axis("month").reset_index()
    return result
def grouped_metric(df, group_key, metric_key="revenue", agg="sum"):
    g=find_col(df,group_key); m=numeric(df,metric_key)
    if g is None or m is None:return None
    x=pd.DataFrame({"group":df[g].astype(str),"metric":m}).dropna()
    return x.groupby("group",as_index=False).metric.agg(agg).sort_values("metric",ascending=False)
def quality_report(df):
    return {"missing_cells":int(df.isna().sum().sum()),"duplicate_rows":int(df.duplicated().sum()),
      "completeness_pct":round(100*(1-df.isna().sum().sum()/max(1,df.size)),2),
      "numeric_columns":int(len(df.select_dtypes(include="number").columns)),
      "categorical_columns":int(len(df.select_dtypes(exclude="number").columns))}
