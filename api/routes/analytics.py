from fastapi import APIRouter,HTTPException
import pandas as pd
from api.schemas.models import DatasetPayload,SimulationPayload
from src.analytics.kpis import summary,quality_report
from src.recommendations.engine import generate_recommendations
from src.simulations.scenarios import simulate
router=APIRouter(prefix="/analytics",tags=["Analytics"])
def frame(payload):
    try:return pd.DataFrame(payload.records)
    except Exception as e:raise HTTPException(422,str(e))
@router.post("/summary")
def summary_route(p:DatasetPayload): return summary(frame(p))
@router.post("/revenue")
def revenue_route(p:DatasetPayload):
    df=frame(p); s=summary(df)
    if "revenue" not in s: raise HTTPException(422,"Revenue field not detected.")
    return {"revenue":s["revenue"],"aov":s.get("aov")}
@router.post("/profitability")
def profitability_route(p:DatasetPayload):
    df=frame(p); s=summary(df)
    if "profit" not in s: raise HTTPException(422,"Revenue and cost/profit fields required.")
    return {"profit":s["profit"],"margin":s.get("margin")}
@router.post("/data-quality")
def quality_route(p:DatasetPayload): return quality_report(frame(p))
@router.post("/recommendations")
def recommendations_route(p:DatasetPayload): return generate_recommendations(frame(p))
@router.post("/simulation")
def simulation_route(p:SimulationPayload): return simulate(**p.model_dump())
@router.post("/customer-segmentation")
def customer_route(p:DatasetPayload):
    df=frame(p)
    c=next((x for x in df.columns if str(x).lower() in ["customer_id","customer"]),None)
    if not c: raise HTTPException(422,"Customer ID field required.")
    return {"customers":int(df[c].nunique()),"records_per_customer":df.groupby(c).size().describe().to_dict()}
@router.post("/forecast")
def forecast_route(p:DatasetPayload):
    df=frame(p)
    from src.analytics.kpis import find_col
    d=find_col(df,"date"); r=find_col(df,"revenue")
    if not d or not r: raise HTTPException(422,"Date and revenue columns required.")
    from src.analytics.forecast import forecast_series
    try:
        hist,future,metrics=forecast_series(df,d,r,30)
        return {"metrics":metrics,"forecast":future.to_dict(orient="records")}
    except Exception as e: raise HTTPException(422,str(e))
@router.post("/churn")
def churn_route(p:DatasetPayload):
    raise HTTPException(422,"Churn modelling requires a labelled churn/retention target and is not inferred from transaction-only data.")
@router.post("/pricing")
def pricing_route(p:SimulationPayload): return simulate(**p.model_dump())
