import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score,mean_absolute_error,mean_squared_error,r2_score
from sklearn.ensemble import RandomForestClassifier,RandomForestRegressor,GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression,LinearRegression
def train_model(df,target,task="Regression",algorithm="Random Forest",test_size=.2):
    data=df.select_dtypes(include="number").copy()
    if target not in data: raise ValueError("Target must be a numeric column for this workflow.")
    data=data.dropna()
    if len(data)<30: raise ValueError("At least 30 complete numeric rows are required.")
    X=data.drop(columns=[target]); y=data[target]
    if X.empty: raise ValueError("At least one numeric feature is required.")
    X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=test_size,random_state=42)
    if task=="Classification":
        y=(y>y.median()).astype(int); y_train=y.loc[X_train.index]; y_test=y.loc[X_test.index]
        model=RandomForestClassifier(n_estimators=160,random_state=42) if algorithm=="Random Forest" else LogisticRegression(max_iter=1000)
        model.fit(X_train,y_train); p=model.predict(X_test)
        metrics={"Accuracy":accuracy_score(y_test,p),"Precision":precision_score(y_test,p,zero_division=0),
          "Recall":recall_score(y_test,p,zero_division=0),"F1":f1_score(y_test,p,zero_division=0)}
    else:
        model=RandomForestRegressor(n_estimators=160,random_state=42) if algorithm=="Random Forest" else (GradientBoostingRegressor(random_state=42) if algorithm=="Gradient Boosting" else LinearRegression())
        model.fit(X_train,y_train); p=model.predict(X_test)
        metrics={"MAE":mean_absolute_error(y_test,p),"RMSE":mean_squared_error(y_test,p)**.5,"R2":r2_score(y_test,p)}
    return model,metrics,pd.DataFrame({"actual":y_test.values,"predicted":p})
