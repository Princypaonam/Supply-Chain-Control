from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import pandas as pd
import joblib
import os
import uvicorn
from datetime import date
from enum import Enum

try:
    from temporal_engine import calculate_temporal_distribution
    from inventory_engine import calculate_inventory_metrics
    from risk_agent import analyze_risks_and_explain
except ImportError:
    from src.temporal_engine import calculate_temporal_distribution
    from src.inventory_engine import calculate_inventory_metrics
    from src.risk_agent import analyze_risks_and_explain

app = FastAPI(title="Supply Chain Control Tower V5")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_path = os.path.join(base_dir, 'models', 'material_forecasting_model.pkl')
if os.path.exists(model_path):
    model = joblib.load(model_path)
else:
    model = None
    print(f"Warning: Model not found at {model_path}")

@app.get("/")
def serve_frontend():
    index_path = os.path.join(FRONTEND_DIR, 'index.html')
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Supply Chain Control Tower API", "docs": "/docs", "predict": "POST /predict"}

@app.get("/style.css")
def serve_css():
    return FileResponse(os.path.join(FRONTEND_DIR, 'style.css'), media_type='text/css')

@app.get("/script.js")
def serve_js():
    return FileResponse(os.path.join(FRONTEND_DIR, 'script.js'), media_type='application/javascript')

class LocationEnum(str, Enum):
    North = 'North'
    South = 'South'
    East = 'East'
    West = 'West'
    Central = 'Central'

class TowerEnum(str, Enum):
    Suspension = 'Suspension'
    Tension = 'Tension'
    Transposition = 'Transposition'
    Special = 'Special'

class SubstationEnum(str, Enum):
    AIS = 'AIS'
    GIS = 'GIS'
    Hybrid = 'Hybrid'

class PredictionRequest(BaseModel):
    budget_cr: float = Field(..., gt=0)
    location: LocationEnum
    tower_type: TowerEnum
    substation_type: SubstationEnum
    tax_rate: float = Field(..., ge=0)
    start_date: date
    duration_months: int = Field(..., gt=0)

@app.post("/predict")
def predict(request: PredictionRequest):
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")

    inputs_dict = request.dict()
    
    input_df = pd.DataFrame([{
        'budget_cr': request.budget_cr,
        'location': request.location.value,
        'tower_type': request.tower_type.value,
        'substation_type': request.substation_type.value,
        'tax_rate': request.tax_rate,
        'duration_months': request.duration_months
    }])
    
    pred = model.predict(input_df)[0]
    
    totals = {
        "steel_tons": max(0, pred[0]),
        "cement_m3": max(0, pred[1]),
        "conductors_km": max(0, pred[2]),
        "transformers_count": max(0, pred[3])
    }
    
    # 1. Temporal Schedule
    schedule = calculate_temporal_distribution(request.start_date, request.duration_months, totals)
    
    # 2. Inventory Metrics (EOQ, ROP, Safety Stock)
    inventory_metrics = calculate_inventory_metrics(totals, request.duration_months)
    
    # 3. AI Risk & Explanations
    ai_insights = analyze_risks_and_explain(inputs_dict, totals, inventory_metrics)
    
    # 4. Financials (including Transportation)
    unit_prices = {'steel_tons': 60000, 'cement_m3': 4000, 'conductors_km': 150000, 'transformers_count': 2500000}
    procurement_cost = sum(totals[k] * unit_prices[k] for k in totals.keys())
    
    # Transportation Cost Logic (Heavy materials * Distance factor)
    # North/East are far/hard terrain -> higher multiplier
    transport_multipliers = {'North': 1.5, 'East': 1.4, 'South': 1.0, 'West': 1.1, 'Central': 1.0}
    # Assume 1 ton of steel costs 2000 INR to transport, 1m3 cement costs 1000 INR
    base_transport = (totals['steel_tons'] * 2000) + (totals['cement_m3'] * 1000) + (totals['transformers_count'] * 50000)
    transport_cost = base_transport * transport_multipliers[request.location.value]
    
    tax_amount = (procurement_cost + transport_cost) * request.tax_rate
    
    return {
        "totals": {k: round(v, 2) for k,v in totals.items()},
        "schedule": schedule,
        "inventory": inventory_metrics,
        "ai": ai_insights,
        "costs": {
            "procurement_inr": round(procurement_cost, 2),
            "transport_inr": round(transport_cost, 2),
            "tax_inr": round(tax_amount, 2),
            "total_inr": round(procurement_cost + transport_cost + tax_amount, 2)
        }
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
