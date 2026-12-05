import pandas as pd, numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
def forecast_series(df,date_col,target_col,horizon=30,model_name="Gradient Boosting"):
    x=df[[date_col,target_col]].copy()
    x[date_col]=pd.to_datetime(x[date_col],errors="coerce")
    x[target_col]=pd.to_numeric(x[target_col],errors="coerce")
    x=x.dropna().groupby(date_col,as_index=False)[target_col].sum().sort_values(date_col)
    if len(x)<20: raise ValueError("At least 20 dated observations are required for a meaningful forecast.")
    x=x.set_index(date_col).resample("D")[target_col].sum().fillna(0).reset_index()
    x["t"]=np.arange(len(x)); x["dow"]=x[date_col].dt.dayofweek; x["month"]=x[date_col].dt.month
    split=max(10,int(len(x)*.8)); train=x.iloc[:split]; test=x.iloc[split:]
    Model=RandomForestRegressor if model_name=="Random Forest" else GradientBoostingRegressor
    model=Model(n_estimators=180,random_state=42) if Model is RandomForestRegressor else Model(random_state=42)
    features=["t","dow","month"]; model.fit(train[features],train[target_col])
    pred=model.predict(test[features]) if len(test) else np.array([])
    metrics={"MAE":float(mean_absolute_error(test[target_col],pred)) if len(pred) else None,
      "RMSE":float(np.sqrt(mean_squared_error(test[target_col],pred))) if len(pred) else None,
      "R2":float(r2_score(test[target_col],pred)) if len(pred)>1 else None}
    model.fit(x[features],x[target_col])
    future=pd.date_range(x[date_col].max()+pd.Timedelta(days=1),periods=horizon,freq="D")
    f=pd.DataFrame({"date":future,"t":np.arange(len(x),len(x)+horizon)})
    f["dow"]=f.date.dt.dayofweek; f["month"]=f.date.dt.month
    f["prediction"]=np.maximum(0,model.predict(f[features]))
    hist=x[[date_col,target_col]].rename(columns={date_col:"date",target_col:"actual"})
    return hist,f,metrics
