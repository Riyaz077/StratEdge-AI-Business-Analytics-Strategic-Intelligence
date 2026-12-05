def simulate(base_revenue, base_cost, revenue_change=0, cost_change=0, demand_change=0, price_change=0):
    # Revenue response is an explicit additive scenario assumption; price and demand compound.
    revenue_factor=(1+revenue_change/100)*(1+demand_change/100)*(1+price_change/100)
    new_revenue=float(base_revenue)*revenue_factor
    new_cost=float(base_cost)*(1+cost_change/100)*(1+demand_change/100)
    return {"baseline_revenue":float(base_revenue),"scenario_revenue":new_revenue,
      "revenue_delta":new_revenue-float(base_revenue),"baseline_cost":float(base_cost),
      "scenario_cost":new_cost,"scenario_profit":new_revenue-new_cost,
      "baseline_profit":float(base_revenue)-float(base_cost),
      "profit_delta":(new_revenue-new_cost)-(float(base_revenue)-float(base_cost)),
      "scenario_margin":((new_revenue-new_cost)/new_revenue*100) if new_revenue else None,
      "assumption":"Revenue, demand, and price adjustments compound; cost changes scale baseline cost and demand."}
