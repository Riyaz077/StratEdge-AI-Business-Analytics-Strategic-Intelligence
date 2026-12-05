import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
import streamlit as st
import pandas as pd
import plotly.express as px
from src.data.sample_data import build_sample_data
from src.data.ingestion import load_uploaded_file,profile_dataframe,SUPPORTED
from src.analytics.kpis import summary,find_col,numeric,grouped_metric,quality_report
from src.analytics.forecast import forecast_series
from src.recommendations.engine import generate_recommendations
from src.simulations.scenarios import simulate
from src.machine_learning.modeling import train_model
from src.utilities.export import csv_bytes
from components.ui import inject_css,header,footer
from dashboard.config import WORKSPACES

st.set_page_config(page_title="StratEdge AI",page_icon=str(ROOT/"assets"/"favicon.svg"),layout="wide",initial_sidebar_state="expanded")
inject_css()
if "data" not in st.session_state:
    st.session_state.data=build_sample_data()
    st.session_state.original=st.session_state.data.copy()
    st.session_state.dataset_name="Sample Business Dataset"
if "workspace" not in st.session_state: st.session_state.workspace=WORKSPACES[0][0]
df=st.session_state.data
with st.sidebar:
    st.image(str(ROOT/"assets"/"logo.svg"),use_container_width=True)
    st.caption("ENTERPRISE INTELLIGENCE")
    st.divider()
    active_group=None
    for i,(name,group) in enumerate(WORKSPACES,1):
        if group!=active_group:
            st.markdown(f'<div class="section-kicker" style="margin:12px 0 6px">{group}</div>',unsafe_allow_html=True); active_group=group
        if st.button(f"{i:02d}  {name}",key=f"nav_{i}",use_container_width=True,type="primary" if st.session_state.workspace==name else "secondary"):
            st.session_state.workspace=name; st.rerun()
    st.divider()
    st.caption("DATA CONNECTION")
    st.write("● Connected" if st.session_state.dataset_name else "○ Disconnected")
    st.caption(st.session_state.dataset_name)
    st.caption("STRATEDGE AI · v1.0.0")

st.markdown('<div class="small-muted">GLOBAL DATA INGESTION · CSV · XLSX · XLS · JSON · PARQUET · TXT · XML · ZIP · SQLITE</div>',unsafe_allow_html=True)
up=st.file_uploader("Upload business dataset",type=SUPPORTED,label_visibility="collapsed",help="Upload a supported business file to use it across all workspaces.")
c1,c2,c3=st.columns([1,1,5])
with c1:
    if st.button("Load uploaded data",disabled=up is None):
        try:
            newdf=load_uploaded_file(up)
            if newdf.empty: st.warning("The uploaded dataset is empty.")
            else:
                st.session_state.original=newdf.copy(); st.session_state.data=newdf.copy(); st.session_state.dataset_name=up.name
                st.success(f"Loaded {len(newdf):,} records."); st.rerun()
        except Exception as e: st.error(f"Import failed: {e}")
with c2:
    if st.button("Reset sample data"):
        st.session_state.data=build_sample_data(); st.session_state.original=st.session_state.data.copy()
        st.session_state.dataset_name="Sample Business Dataset"; st.rerun()
df=st.session_state.data
module=st.session_state.workspace
header(module,st.session_state.dataset_name,len(df),len(df.columns))
st.title(module)
st.caption("StratEdge AI  /  Strategic Decision Intelligence Workspace")
if df.empty:
    st.warning("The active dataset has no records. Upload a dataset or reset to sample data.")
    st.stop()

# Common date and categorical filters, applied only when available.
filtered=df.copy()
date_col=find_col(df,"date")
if date_col:
    d=pd.to_datetime(df[date_col],errors="coerce")
    if d.notna().any():
        lo,hi=st.columns(2)
        with lo: start=st.date_input("From",value=d.min().date(),key="date_from")
        with hi: end=st.date_input("To",value=d.max().date(),key="date_to")
        filtered=filtered[(d.dt.date>=start)&(d.dt.date<=end)]
for key,label in [("region","Region"),("category","Product category"),("segment","Customer segment")]:
    col=find_col(filtered,key)
    if col:
        vals=sorted(filtered[col].dropna().astype(str).unique())
        chosen=st.multiselect(label,vals,default=vals,key=f"filter_{key}")
        filtered=filtered[filtered[col].astype(str).isin(chosen)]
s=summary(filtered); rev=numeric(filtered,"revenue"); cost=numeric(filtered,"cost")
profit=numeric(filtered,"profit")
if profit is None and rev is not None and cost is not None: profit=rev-cost

def metrics(items):
    cols=st.columns(len(items))
    for c,(label,value) in zip(cols,items):
        c.metric(label,value)
def chart_group(key,metric="revenue",title=None):
    g=grouped_metric(filtered,key,metric)
    if g is not None and not g.empty:
        fig=px.bar(g,x="group",y="metric",title=title or f"{metric.title()} by {key}",template="plotly_dark")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig,use_container_width=True)
    else: st.info(f"Cannot calculate {metric} by {key}: required mapped fields are unavailable.")

if module=="Executive Command Center":
    metrics([("Revenue",f"{s.get('revenue',0):,.0f}" if "revenue" in s else "N/A"),("Profit",f"{s.get('profit',0):,.0f}" if "profit" in s else "N/A"),("Margin",f"{s['margin']:.1f}%" if s.get("margin") is not None else "N/A"),("Orders",f"{len(filtered):,}"),("Customers",f"{s.get('customers','N/A')}"),("Avg. order value",f"{s.get('aov',0):,.2f}" if "aov" in s else "N/A")])
    a,b=st.columns(2)
    with a:
        if s.get("monthly") is not None: st.plotly_chart(px.line(s["monthly"],x="month",y="revenue",title="Monthly revenue trend",template="plotly_dark"),use_container_width=True)
        else: chart_group("region")
    with b: chart_group("category")
    st.subheader("Evidence-based executive recommendations")
    for r in generate_recommendations(filtered):
        with st.expander(f"{r['priority']} · {r['issue']}",expanded=True):
            st.write("**Evidence:**",r["evidence"]); st.write("**Recommended action:**",r["action"]); st.caption(r["impact"])
elif module=="Revenue Intelligence":
    if rev is None: st.warning("Map a revenue or sales column to continue.")
    else:
        metrics([("Total revenue",f"{rev.sum():,.2f}"),("Average record value",f"{rev.mean():,.2f}"),("Median",f"{rev.median():,.2f}"),("Revenue records",f"{rev.notna().sum():,}")])
        if date_col:
            t=pd.DataFrame({"date":pd.to_datetime(filtered[date_col],errors="coerce"),"revenue":rev}).dropna().groupby("date",as_index=False).revenue.sum()
            st.plotly_chart(px.line(t,x="date",y="revenue",title="Revenue over time",template="plotly_dark"),use_container_width=True)
        a,b=st.columns(2)
        with a: chart_group("category")
        with b: chart_group("region")
elif module=="Profitability Analytics":
    if rev is None or cost is None: st.warning("Profitability requires both revenue/sales and cost/COGS fields. Revenue is not treated as profit.")
    else:
        p=rev-cost
        metrics([("Gross profit",f"{p.sum():,.2f}"),("Gross margin",f"{p.sum()/rev.sum()*100:.2f}%" if rev.sum() else "N/A"),("Cost / revenue",f"{cost.sum()/rev.sum()*100:.2f}%" if rev.sum() else "N/A")])
        chart_group("category","profit","Profit by category")
        st.dataframe(pd.DataFrame({"revenue":rev,"cost":cost,"calculated_profit":p}).head(100),use_container_width=True)
elif module=="Customer Intelligence":
    cust=find_col(filtered,"customer")
    if not cust: st.warning("Customer ID is required for customer intelligence.")
    else:
        x=filtered.copy(); x["_rev"]=rev if rev is not None else 0
        rfm=x.groupby(cust).agg(frequency=(cust,"size"),monetary=("_rev","sum")).reset_index()
        if date_col:
            x["_date"]=pd.to_datetime(x[date_col],errors="coerce")
            last=x.groupby(cust)._date.max(); rfm["recency_days"]=(x["_date"].max()-rfm[cust].map(last)).dt.days
        metrics([("Customers",f"{len(rfm):,}"),("Repeat customers",f"{(rfm.frequency>1).sum():,}"),("Repeat share",f"{(rfm.frequency>1).mean()*100:.1f}%")])
        st.plotly_chart(px.scatter(rfm,x="frequency",y="monetary",title="Customer frequency vs monetary value",template="plotly_dark"),use_container_width=True)
        st.dataframe(rfm.sort_values("monetary",ascending=False).head(30),use_container_width=True)
        st.caption("CLV is not inferred from a single observed transaction; monetary is historical value in the selected data.")
elif module=="Sales Performance":
    metrics([("Sales records",f"{len(filtered):,}"),("Revenue",f"{rev.sum():,.2f}" if rev is not None else "N/A"),("Average quantity",f"{numeric(filtered,'quantity').mean():.2f}" if numeric(filtered,'quantity') is not None else "N/A")])
    sales_col=next((c for c in filtered.columns if str(c).lower() in ["salesperson","sales_rep","employee"]),None)
    if sales_col and rev is not None:
        g=filtered.assign(_revenue=rev).groupby(sales_col)._revenue.sum().sort_values(ascending=False).reset_index()
        st.plotly_chart(px.bar(g,x=sales_col,y="_revenue",title="Sales performance by representative",template="plotly_dark"),use_container_width=True)
    else: chart_group("region")
elif module=="Marketing Intelligence":
    channel=next((c for c in filtered.columns if str(c).lower() in ["marketing_channel","channel","campaign"]),None)
    spend=numeric(filtered,"campaign_cost")
    if channel and spend is not None:
        g=filtered.assign(spend=spend,_rev=rev if rev is not None else 0).groupby(channel).agg(spend=("spend","sum"),revenue=("_rev","sum")).reset_index()
        g["ROAS"]=g.revenue/g.spend.replace(0,float("nan"))
        st.dataframe(g,use_container_width=True)
        st.plotly_chart(px.bar(g,x=channel,y="ROAS",title="Campaign / channel ROAS",template="plotly_dark"),use_container_width=True)
    else: st.info("Marketing analysis requires a channel/campaign field and campaign_cost. ROAS is not estimated from total revenue without attribution.")
elif module=="Financial Planning":
    if rev is None or cost is None: st.warning("Financial variance and margin require revenue and expense/cost fields.")
    else:
        metrics([("Revenue",f"{rev.sum():,.2f}"),("Cost",f"{cost.sum():,.2f}"),("Operating proxy",f"{(rev-cost).sum():,.2f}")])
        st.caption("Operating proxy is revenue less the mapped cost field; it is not an audited operating-profit measure.")
        chart_group("region","cost","Cost by region")
elif module=="Predictive Analytics":
    if not date_col: st.warning("A date column is required for chronological forecasting.")
    elif rev is None: st.warning("A numeric revenue/sales target is required.")
    else:
        target_col=find_col(filtered,"revenue")
        horizon=st.slider("Forecast horizon (days)",7,90,30)
        algo=st.selectbox("Model",["Gradient Boosting","Random Forest"])
        if st.button("Train forecast"):
            try:
                hist,future,met=forecast_series(filtered,date_col,target_col,horizon,algo)
                st.session_state.forecast=(hist,future,met)
            except Exception as e: st.error(str(e))
        if "forecast" in st.session_state:
            hist,future,met=st.session_state.forecast
            metrics([(k,f"{v:,.3f}" if v is not None else "N/A") for k,v in met.items()])
            fig=px.line(hist,x="date",y="actual",title="Historical observations and forecast",template="plotly_dark")
            fig.add_scatter(x=future.date,y=future.prediction,mode="lines",name="Forecast")
            st.plotly_chart(fig,use_container_width=True); st.dataframe(future,use_container_width=True)
            st.download_button("Download forecast CSV",csv_bytes(future),"forecast.csv","text/csv")
elif module=="Product Intelligence":
    chart_group("product","revenue","Product revenue ranking")
    chart_group("category","quantity","Units by category")
    st.caption("ABC-style ranking is based on cumulative share of observed revenue.")
    product=find_col(filtered,"product")
    if product and rev is not None:
        g=filtered.assign(_r=rev).groupby(product)._r.sum().sort_values(ascending=False).reset_index()
        g["cumulative_share"]=g._r.cumsum()/g._r.sum()
        g["ABC"]=g.cumulative_share.map(lambda x:"A" if x<=.8 else ("B" if x<=.95 else "C"))
        st.dataframe(g,use_container_width=True)
elif module=="Pricing Intelligence":
    if rev is None: st.warning("Revenue is required for pricing scenario analysis.")
    else:
        baseline=float(rev.sum()); base_cost=float(cost.sum()) if cost is not None else 0
        p1,p2,p3=st.columns(3)
        with p1: price_delta=st.slider("Price adjustment (%)",-30,30,0)
        with p2: demand_delta=st.slider("Demand response (%)",-50,50,0)
        with p3: cost_delta=st.slider("Cost adjustment (%)",-30,30,0)
        result=simulate(baseline,base_cost,price_change=price_delta,demand_change=demand_delta,cost_change=cost_delta)
        metrics([("Scenario revenue",f"{result['scenario_revenue']:,.2f}"),("Scenario profit",f"{result['scenario_profit']:,.2f}"),("Profit change",f"{result['profit_delta']:+,.2f}")])
        st.info("Demand response is a user-supplied scenario assumption, not an elasticity estimate. " + result["assumption"])
elif module=="Market Intelligence":
    comp=next((c for c in filtered.columns if str(c).lower() in ["competitor","competitor_name","market_player"]),None)
    if comp and rev is not None: chart_group("region")
    else:
        st.info("No competitor or total-market fields detected. Import competitor data to enable benchmarking; no market share is fabricated.")
        st.download_button("Download competitor template",b"competitor,product_id,region,observed_price,observation_date\n","competitor_template.csv","text/csv")
elif module=="Operational Analytics":
    delivery=next((c for c in filtered.columns if str(c).lower() in ["delivery_days","delivery_time","fulfillment_days"]),None)
    if delivery:
        vals=pd.to_numeric(filtered[delivery],errors="coerce")
        metrics([("Avg. delivery time",f"{vals.mean():.2f} days"),("Median",f"{vals.median():.1f} days"),("Records",f"{vals.notna().sum():,}")])
        st.plotly_chart(px.histogram(filtered,x=delivery,title="Delivery-time distribution",template="plotly_dark"),use_container_width=True)
    else: st.info("Delivery-time fields are unavailable. Add delivery_days or delivery_time to calculate fulfillment metrics.")
    chart_group("region","cost","Operational cost by region")
elif module=="Scenario Planning Studio":
    if rev is None: st.warning("A revenue/sales field is required to run a business scenario.")
    else:
        base=float(rev.sum()); basec=float(cost.sum()) if cost is not None else 0
        a,b,c=st.columns(3)
        with a: rg=st.slider("Revenue growth (%)",-50,100,5)
        with b: cg=st.slider("Cost adjustment (%)",-50,100,0)
        with c: dg=st.slider("Demand change (%)",-50,100,0)
        out=simulate(base,basec,revenue_change=rg,cost_change=cg,demand_change=dg)
        metrics([("Revenue impact",f"{out['revenue_delta']:+,.2f}"),("Profit impact",f"{out['profit_delta']:+,.2f}"),("Scenario margin",f"{out['scenario_margin']:.2f}%" if out["scenario_margin"] is not None else "N/A")])
        st.write(out["assumption"]); st.json(out)
        st.download_button("Export scenario",pd.DataFrame([out]).to_csv(index=False),"scenario.csv","text/csv")
else:
    st.subheader("Data & Model Intelligence")
    q=quality_report(filtered); metrics([("Completeness",f"{q['completeness_pct']:.1f}%"),("Missing cells",f"{q['missing_cells']:,}"),("Duplicate rows",f"{q['duplicate_rows']:,}"),("Numeric fields",str(q["numeric_columns"]))])
    st.dataframe(profile_dataframe(filtered)["profile"],use_container_width=True)
    st.subheader("Data cleaning")
    if st.button("Remove duplicate rows"):
        st.session_state.data=st.session_state.data.drop_duplicates().reset_index(drop=True); st.success("Duplicates removed from processed dataset."); st.rerun()
    st.download_button("Download active dataset CSV",csv_bytes(filtered),"stratedge_active_dataset.csv","text/csv")
    numeric_cols=list(filtered.select_dtypes(include="number").columns)
    if len(numeric_cols)>=2:
        st.plotly_chart(px.imshow(filtered[numeric_cols].corr(),text_auto=".2f",title="Numeric feature correlation",template="plotly_dark"),use_container_width=True)
    st.subheader("Model workbench")
    if numeric_cols:
        target=st.selectbox("Numeric target",numeric_cols)
        task=st.selectbox("Task",["Regression","Classification"])
        alg=st.selectbox("Algorithm",["Random Forest","Gradient Boosting","Linear / Logistic Regression"])
        if st.button("Train model"):
            try:
                model,score,pred=train_model(filtered,target,task,alg)
                st.session_state.model_result=(score,pred)
            except Exception as e: st.error(str(e))
        if "model_result" in st.session_state:
            score,pred=st.session_state.model_result
            metrics([(k,f"{v:.3f}") for k,v in score.items()])
            st.dataframe(pred.head(100),use_container_width=True)
    st.subheader("Column profile")
    st.dataframe(profile_dataframe(filtered)["profile"],use_container_width=True)

st.divider()
with st.expander("Original dataset preview"):
    st.dataframe(st.session_state.original.head(100),use_container_width=True)
with st.expander("Active processed dataset preview"):
    st.dataframe(st.session_state.data.head(100),use_container_width=True)
footer()
