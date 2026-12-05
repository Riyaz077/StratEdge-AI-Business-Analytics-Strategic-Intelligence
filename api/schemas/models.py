from pydantic import BaseModel,Field
from typing import Any
class DatasetPayload(BaseModel):
    records:list[dict[str,Any]]=Field(min_length=1)
class SimulationPayload(BaseModel):
    revenue:float=Field(ge=0); cost:float=Field(ge=0)
    revenue_change:float=0; cost_change:float=0; demand_change:float=0; price_change:float=0
