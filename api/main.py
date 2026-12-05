from fastapi import FastAPI
from api.routes.analytics import router
app=FastAPI(title="StratEdge AI Analytics API",version="1.0.0",description="Reusable business analytics services.")
app.include_router(router)
@app.get("/")
def root(): return {"name":"StratEdge AI","status":"operational","docs":"/docs"}
@app.get("/health")
def health(): return {"status":"healthy"}
