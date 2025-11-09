# Supplier Risk Monitoring System

A comprehensive multi-agent system for continuous supplier risk monitoring with ML-powered risk scoring, automated alerts, and real-time dashboards.

## Features

### Core Capabilities
- **Multi-Agent Architecture**: 6 specialized agents working together
  - `data_agent`: CSV/Excel/API data ingestion
  - `enrichment_agent`: External API lookups for additional data
  - `score_agent`: ML-based risk scoring with SHAP explainability
  - `monitor_agent`: Automated alert generation
  - `comms_agent`: Report generation and notifications
  - `human_review_agent`: Manual overrides and audit trails

### Key Features
- **ML Risk Classification**: Random Forest classifier with Low/Medium/High risk levels
- **SHAP Explainability**: Feature contribution analysis for transparent decisions
- **Real-time Monitoring**: Continuous supplier performance tracking
- **Alert System**: Multi-severity alerts with resolution tracking
- **Audit Logging**: Complete audit trail for compliance
- **Export Options**: CSV and PDF export for all data
- **Streamlit Dashboard**: Interactive web interface

### Monitored Metrics
- Financial Score (0-100)
- Delivery Performance (0-100)
- Compliance Score (0-100)
- ESG Score (0-100)
- Market Reputation (0-100)

## Architecture

### Backend (FastAPI)
- RESTful API with comprehensive endpoints
- Supabase database integration
- Multi-agent coordination
- Export functionality (CSV/PDF)

### Frontend (Streamlit)
- Interactive dashboard with 5 main tabs:
  - **Dashboard**: Overview with risk distribution and quick actions
  - **Suppliers**: Supplier management and detailed views
  - **Alerts**: Alert management and resolution
  - **Reports**: Generate supplier and summary reports
  - **Admin**: Data import, manual overrides, audit logs

### Database (Supabase)
- `suppliers`: Core supplier information
- `risk_scores`: Historical risk assessments
- `alerts`: Alert tracking and resolution
- `audit_logs`: Complete audit trail
- `manual_overrides`: Human review records

## Installation

### Prerequisites
- Python 3.8+
- Supabase account
- pip package manager

### Setup

1. **Clone or extract the project**
```bash
cd supplier-risk-monitoring
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**
Create a `.env` file in the project root:
```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
```

4. **Database setup**
The database schema is automatically created via Supabase migrations. Tables include:
- suppliers
- risk_scores
- alerts
- audit_logs
- manual_overrides

5. **Load sample data**
```bash
python3 backend/utils/simple_data_generator.py
python3 -c "from backend.agents.data_agent import DataAgent; agent = DataAgent(); print(agent.ingest_csv('data/supplier_sample.csv'))"
```

## Running the Application

### Option 1: Streamlit Dashboard (Recommended)
```bash
streamlit run frontend/app.py
```
Access at: http://localhost:8501

### Option 2: FastAPI Backend
```bash
python3 backend/main.py
```
API docs at: http://localhost:8000/docs

### Option 3: Run Both
Terminal 1:
```bash
python3 backend/main.py
```

Terminal 2:
```bash
streamlit run frontend/app.py
```

## Usage Guide

### 1. Initial Setup
- Load sample data using the Admin tab or via CSV import
- Train the ML model: Click "Train ML Model" on Dashboard

### 2. Monitor Suppliers
- Click "Run Monitoring" to scan all suppliers and generate alerts
- View risk distribution in the Dashboard tab
- Check active alerts in the Alerts tab

### 3. Score Suppliers
- Batch scoring: Click "Score All Suppliers" on Dashboard
- Individual scoring: Use "Score" button on supplier detail view
- View risk history and feature contributions

### 4. Manage Alerts
- Filter alerts by severity: Critical, High, Medium, Low
- Resolve alerts using the "Resolve" button
- View alert statistics and trends

### 5. Generate Reports
- **Supplier Report**: Detailed report for a specific supplier
- **Summary Report**: System-wide overview with risk distribution
- Export reports as PDF or CSV

### 6. Manual Overrides
- Override risk scores with justification
- Update supplier metrics manually
- Track all changes in audit logs

## API Endpoints

### Suppliers
- `GET /suppliers` - List all suppliers
- `GET /suppliers/{id}` - Get supplier details
- `POST /suppliers/{id}` - Update supplier
- `POST /suppliers/import` - Import CSV

### Risk Scoring
- `POST /suppliers/{id}/score` - Score a supplier
- `POST /suppliers/score-all` - Batch score
- `GET /suppliers/{id}/risk-history` - Get risk history
- `POST /model/train` - Train ML model

### Alerts
- `GET /alerts` - List alerts
- `POST /alerts/monitor` - Run monitoring
- `POST /alerts/{id}/resolve` - Resolve alert
- `GET /alerts/statistics` - Get statistics

### Reports
- `GET /reports/supplier/{id}` - Supplier report
- `GET /reports/summary` - Summary report

### Export
- `GET /export/suppliers/csv` - Export suppliers as CSV
- `GET /export/supplier/{id}/pdf` - Export supplier report as PDF
- `GET /export/alerts/csv` - Export alerts as CSV
- `GET /export/risk-scores/csv` - Export risk scores as CSV
- `GET /export/summary/pdf` - Export summary as PDF

### Review & Audit
- `POST /review/override/{id}` - Override risk score
- `POST /review/update/{id}` - Manual update
- `GET /review/overrides` - List overrides
- `GET /audit/{id}` - Get audit trail

## Testing

Run unit tests:
```bash
pytest tests/ -v
```

Or run specific test files:
```bash
pytest tests/test_agents.py -v
pytest tests/test_models.py -v
```

## Project Structure

```
supplier-risk-monitoring/
├── backend/
│   ├── agents/
│   │   ├── data_agent.py          # Data ingestion
│   │   ├── enrichment_agent.py    # External enrichment
│   │   ├── score_agent.py         # ML risk scoring
│   │   ├── monitor_agent.py       # Alert generation
│   │   ├── comms_agent.py         # Reports & notifications
│   │   └── human_review_agent.py  # Manual overrides
│   ├── models/
│   │   └── risk_model.py          # ML model
│   ├── routes/
│   │   └── export_routes.py       # Export endpoints
│   ├── utils/
│   │   ├── supabase_client.py     # Database client
│   │   └── simple_data_generator.py  # Sample data
│   └── main.py                    # FastAPI app
├── frontend/
│   └── app.py                     # Streamlit dashboard
├── data/
│   └── supplier_sample.csv        # Sample dataset (200 rows)
├── tests/
│   ├── test_agents.py             # Agent tests
│   └── test_models.py             # Model tests
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
└── README.md                      # This file
```

## Sample Data

The `supplier_sample.csv` contains 200 synthetic supplier records with:
- Supplier codes (SUP00001 - SUP00200)
- Company names
- Countries (15 different countries)
- Industries (10 different industries)
- 5 performance metrics (0-100 scale)
- Status (active/inactive)
- Creation timestamps

## Key Technologies

- **Backend**: FastAPI, Python 3.8+
- **Frontend**: Streamlit
- **Database**: Supabase (PostgreSQL)
- **ML**: scikit-learn, SHAP
- **Export**: ReportLab (PDF), CSV
- **Testing**: pytest

## Machine Learning

### Model Details
- **Algorithm**: Random Forest Classifier
- **Features**: 5 supplier metrics
- **Output**: Low/Medium/High risk classification
- **Explainability**: SHAP values for feature contributions

### Training
- Automatic training with 10+ suppliers
- Balanced class weights
- 100 estimators, max depth 10
- Model versioning and persistence

### Scoring
- Real-time predictions
- Probability scores (0-1)
- Feature importance ranking
- Historical tracking

## Security & Compliance

### Row Level Security (RLS)
- Enabled on all database tables
- Public read/write policies for MVP
- Audit logging for all actions

### Audit Trail
- All data changes logged
- User identification
- Timestamp tracking
- Change history preservation

### Manual Override
- Requires reason and reviewer
- Original data preserved
- Full audit trail
- Version history

## Troubleshooting

### Database Connection Issues
```bash
# Check environment variables
cat .env

# Verify Supabase credentials
python3 -c "from backend.utils.supabase_client import get_client; client = get_client(); print('Connected!')"
```

### Import Errors
```bash
# Ensure all dependencies installed
pip install -r requirements.txt

# Check Python path
python3 -c "import sys; print(sys.path)"
```

### Model Training Issues
- Ensure at least 10 suppliers in database
- Check data quality (no NULL values)
- Verify scikit-learn installation

### PDF Generation Issues
```bash
# Install reportlab if missing
pip install reportlab
```

## Future Enhancements

- OAuth authentication
- Email notifications (SMTP integration)
- Real-time external API enrichment
- Advanced ML models (XGBoost, Neural Networks)
- Custom alert rules engine
- Multi-tenant support
- GraphQL API
- Mobile app

## Support

For issues or questions:
1. Check the README
2. Review API documentation at `/docs`
3. Check database schema in Supabase
4. Review audit logs for errors

## License

MIT License - See LICENSE file for details

## Authors

Built with Claude Code - Supplier Risk Monitoring MVP v1.0.0
