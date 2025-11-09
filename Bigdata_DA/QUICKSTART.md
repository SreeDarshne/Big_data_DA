# Quick Start Guide

Get the Supplier Risk Monitoring System running in 5 minutes!

## Prerequisites
- Python 3.8+ installed
- Supabase account (free tier works)

## Setup Steps

### 1. Install Dependencies (1 min)
```bash
pip install -r requirements.txt
```

### 2. Configure Supabase (2 min)

Create `.env` file:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

Get these from: Supabase Dashboard > Settings > API

### 3. Load Sample Data (1 min)
```bash
# Generate sample data (200 suppliers)
python3 backend/utils/simple_data_generator.py

# Import to database
python3 -c "from backend.agents.data_agent import DataAgent; agent = DataAgent(); print(agent.ingest_csv('data/supplier_sample.csv'))"
```

### 4. Launch Dashboard (1 min)
```bash
streamlit run frontend/app.py
```

Open browser to: http://localhost:8501

## First Actions

1. **Dashboard Tab**: Click "Train ML Model" button
2. **Dashboard Tab**: Click "Score All Suppliers" button
3. **Dashboard Tab**: Click "Run Monitoring" button
4. **Suppliers Tab**: Browse supplier list and click "Score" on any supplier
5. **Alerts Tab**: View generated alerts

## Done!

You now have a fully functional supplier risk monitoring system with:
- 200 sample suppliers loaded
- Trained ML model
- Risk scores calculated
- Active monitoring alerts
- Interactive dashboard

## Next Steps

- Import your own supplier data (Admin > Data Import)
- Generate PDF reports (Reports tab)
- Set manual overrides (Admin > Manual Override)
- Explore API at: http://localhost:8000/docs (run `python3 backend/main.py` first)

## Troubleshooting

**Error: Module not found**
```bash
pip install -r requirements.txt
```

**Error: Supabase connection failed**
- Check `.env` file exists and has correct credentials
- Verify Supabase project is active

**Error: No data to train model**
- Run step 3 to load sample data
- Verify import success

## Support

See README.md for detailed documentation.
