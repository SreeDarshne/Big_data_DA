from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.data_agent import DataAgent
from agents.enrichment_agent import EnrichmentAgent
from agents.score_agent import ScoreAgent
from agents.monitor_agent import MonitorAgent
from agents.comms_agent import CommsAgent
from agents.human_review_agent import HumanReviewAgent
from routes.export_routes import router as export_router

app = FastAPI(title="Supplier Risk Monitoring API", version="1.0.0")

app.include_router(export_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

data_agent = DataAgent()
enrichment_agent = EnrichmentAgent()
score_agent = ScoreAgent()
monitor_agent = MonitorAgent()
comms_agent = CommsAgent()
review_agent = HumanReviewAgent()

class SupplierUpdate(BaseModel):
    financial_score: Optional[float] = None
    delivery_performance: Optional[float] = None
    compliance_score: Optional[float] = None
    esg_score: Optional[float] = None
    market_reputation: Optional[float] = None
    status: Optional[str] = None

class RiskOverride(BaseModel):
    new_risk_level: str
    reason: str
    reviewer: str

class ManualUpdate(BaseModel):
    updates: Dict[str, Any]
    reviewer: str
    reason: str

@app.get("/")
async def root():
    return {
        "message": "Supplier Risk Monitoring API",
        "version": "1.0.0",
        "endpoints": {
            "suppliers": "/suppliers",
            "risk_scores": "/suppliers/{id}/score",
            "alerts": "/alerts",
            "reports": "/reports"
        }
    }

@app.get("/suppliers")
async def get_suppliers(status: Optional[str] = None, country: Optional[str] = None):
    filters = {}
    if status:
        filters['status'] = status
    if country:
        filters['country'] = country

    suppliers = data_agent.fetch_suppliers(filters)
    return {"suppliers": suppliers, "count": len(suppliers)}

@app.get("/suppliers/{supplier_id}")
async def get_supplier(supplier_id: str):
    suppliers = data_agent.fetch_suppliers()
    supplier = next((s for s in suppliers if s['id'] == supplier_id), None)

    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    return {"supplier": supplier}

@app.post("/suppliers/{supplier_id}")
async def update_supplier(supplier_id: str, update: SupplierUpdate):
    updates = update.dict(exclude_none=True)
    result = data_agent.update_supplier(supplier_id, updates)

    if not result['success']:
        raise HTTPException(status_code=400, detail=result.get('error'))

    return result

@app.post("/suppliers/import")
async def import_suppliers(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")

    temp_path = f"/tmp/{file.filename}"
    with open(temp_path, "wb") as f:
        content = await file.read()
        f.write(content)

    result = data_agent.ingest_csv(temp_path)

    os.remove(temp_path)

    if not result['success']:
        raise HTTPException(status_code=400, detail=result.get('error'))

    return result

@app.post("/suppliers/{supplier_id}/score")
async def score_supplier(supplier_id: str):
    result = score_agent.score_supplier(supplier_id)

    if not result['success']:
        raise HTTPException(status_code=400, detail=result.get('error'))

    return result

@app.post("/suppliers/score-all")
async def score_all_suppliers():
    result = score_agent.batch_score()
    return result

@app.get("/suppliers/{supplier_id}/risk-history")
async def get_risk_history(supplier_id: str, limit: int = 10):
    history = score_agent.get_risk_history(supplier_id, limit)
    return {"supplier_id": supplier_id, "history": history}

@app.post("/model/train")
async def train_model():
    result = score_agent.train_model()

    if not result['success']:
        raise HTTPException(status_code=400, detail=result.get('error'))

    return result

@app.get("/alerts")
async def get_alerts(severity: Optional[str] = None):
    alerts = monitor_agent.get_active_alerts(severity)
    return {"alerts": alerts, "count": len(alerts)}

@app.post("/alerts/monitor")
async def monitor_suppliers():
    result = monitor_agent.monitor_suppliers()
    return result

@app.post("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str, resolved_by: str = "system"):
    result = monitor_agent.resolve_alert(alert_id, resolved_by)

    if not result['success']:
        raise HTTPException(status_code=400, detail=result.get('error'))

    return result

@app.get("/alerts/statistics")
async def get_alert_statistics():
    stats = monitor_agent.get_alert_statistics()
    return stats

@app.get("/reports/supplier/{supplier_id}")
async def get_supplier_report(supplier_id: str):
    result = comms_agent.generate_supplier_report(supplier_id)

    if not result['success']:
        raise HTTPException(status_code=400, detail=result.get('error'))

    return result

@app.get("/reports/summary")
async def get_summary_report():
    result = comms_agent.generate_summary_report()

    if not result['success']:
        raise HTTPException(status_code=400, detail=result.get('error'))

    return result

@app.post("/review/override/{supplier_id}")
async def override_risk(supplier_id: str, override: RiskOverride):
    result = review_agent.override_risk_score(
        supplier_id,
        override.new_risk_level,
        override.reason,
        override.reviewer
    )

    if not result['success']:
        raise HTTPException(status_code=400, detail=result.get('error'))

    return result

@app.post("/review/update/{supplier_id}")
async def manual_update(supplier_id: str, update: ManualUpdate):
    result = review_agent.update_supplier_metrics(
        supplier_id,
        update.updates,
        update.reviewer,
        update.reason
    )

    if not result['success']:
        raise HTTPException(status_code=400, detail=result.get('error'))

    return result

@app.get("/review/overrides")
async def get_overrides(supplier_id: Optional[str] = None):
    overrides = review_agent.get_override_history(supplier_id)
    return {"overrides": overrides, "count": len(overrides)}

@app.get("/audit/{supplier_id}")
async def get_audit_trail(supplier_id: str, limit: int = 50):
    audit_trail = review_agent.get_audit_trail(supplier_id, limit)
    return {"supplier_id": supplier_id, "audit_trail": audit_trail}

@app.get("/enrichment/{supplier_id}")
async def enrich_supplier(supplier_id: str):
    result = enrichment_agent.enrich_supplier_sync(supplier_id, f"SUP{supplier_id}")
    return {"supplier_id": supplier_id, "enriched_data": result}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
