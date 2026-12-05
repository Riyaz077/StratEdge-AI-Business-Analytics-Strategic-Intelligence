import pandas as pd
from src.data.sample_data import build_sample_data
from src.analytics.kpis import summary,quality_report
from src.simulations.scenarios import simulate
from src.recommendations.engine import generate_recommendations
def test_sample_and_kpis():
    df=build_sample_data(150,7); s=summary(df)
    assert len(df)==150 and s["revenue"]>0 and s["profit"]>0
def test_quality():
    df=pd.DataFrame({"x":[1,1,None]})
    q=quality_report(df)
    assert q["duplicate_rows"]==1 and q["missing_cells"]==1
def test_simulation():
    x=simulate(100,60,revenue_change=10)
    assert round(x["scenario_revenue"],2)==110 and x["profit_delta"]>0
def test_recommendations():
    assert len(generate_recommendations(build_sample_data(200)))>=1
