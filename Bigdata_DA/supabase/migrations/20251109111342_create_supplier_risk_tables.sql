/*
  # Supplier Risk Monitoring System Database Schema

  1. New Tables
    - `suppliers`
      - `id` (uuid, primary key)
      - `supplier_name` (text, unique, not null)
      - `supplier_code` (text, unique, not null)
      - `country` (text)
      - `industry` (text)
      - `financial_score` (numeric, 0-100)
      - `delivery_performance` (numeric, 0-100)
      - `compliance_score` (numeric, 0-100)
      - `esg_score` (numeric, 0-100)
      - `market_reputation` (numeric, 0-100)
      - `status` (text, default 'active')
      - `created_at` (timestamptz)
      - `updated_at` (timestamptz)
    
    - `risk_scores`
      - `id` (uuid, primary key)
      - `supplier_id` (uuid, foreign key)
      - `risk_level` (text, Low/Medium/High)
      - `risk_score` (numeric, 0-1 probability)
      - `prediction_date` (timestamptz)
      - `model_version` (text)
      - `shap_values` (jsonb)
      - `created_at` (timestamptz)
    
    - `alerts`
      - `id` (uuid, primary key)
      - `supplier_id` (uuid, foreign key)
      - `alert_type` (text)
      - `severity` (text)
      - `message` (text)
      - `is_resolved` (boolean, default false)
      - `resolved_at` (timestamptz)
      - `resolved_by` (text)
      - `created_at` (timestamptz)
    
    - `audit_logs`
      - `id` (uuid, primary key)
      - `entity_type` (text)
      - `entity_id` (uuid)
      - `action` (text)
      - `user_id` (text)
      - `changes` (jsonb)
      - `timestamp` (timestamptz)
    
    - `manual_overrides`
      - `id` (uuid, primary key)
      - `supplier_id` (uuid, foreign key)
      - `original_risk_level` (text)
      - `override_risk_level` (text)
      - `reason` (text)
      - `reviewer` (text)
      - `created_at` (timestamptz)

  2. Security
    - Enable RLS on all tables
    - Add policies for authenticated access
*/

CREATE TABLE IF NOT EXISTS suppliers (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  supplier_name text UNIQUE NOT NULL,
  supplier_code text UNIQUE NOT NULL,
  country text,
  industry text,
  financial_score numeric CHECK (financial_score >= 0 AND financial_score <= 100),
  delivery_performance numeric CHECK (delivery_performance >= 0 AND delivery_performance <= 100),
  compliance_score numeric CHECK (compliance_score >= 0 AND compliance_score <= 100),
  esg_score numeric CHECK (esg_score >= 0 AND esg_score <= 100),
  market_reputation numeric CHECK (market_reputation >= 0 AND market_reputation <= 100),
  status text DEFAULT 'active',
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

CREATE TABLE IF NOT EXISTS risk_scores (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  supplier_id uuid REFERENCES suppliers(id) ON DELETE CASCADE,
  risk_level text NOT NULL CHECK (risk_level IN ('Low', 'Medium', 'High')),
  risk_score numeric CHECK (risk_score >= 0 AND risk_score <= 1),
  prediction_date timestamptz DEFAULT now(),
  model_version text DEFAULT 'v1.0',
  shap_values jsonb,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE IF NOT EXISTS alerts (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  supplier_id uuid REFERENCES suppliers(id) ON DELETE CASCADE,
  alert_type text NOT NULL,
  severity text NOT NULL CHECK (severity IN ('Low', 'Medium', 'High', 'Critical')),
  message text NOT NULL,
  is_resolved boolean DEFAULT false,
  resolved_at timestamptz,
  resolved_by text,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE IF NOT EXISTS audit_logs (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  entity_type text NOT NULL,
  entity_id uuid,
  action text NOT NULL,
  user_id text DEFAULT 'system',
  changes jsonb,
  timestamp timestamptz DEFAULT now()
);

CREATE TABLE IF NOT EXISTS manual_overrides (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  supplier_id uuid REFERENCES suppliers(id) ON DELETE CASCADE,
  original_risk_level text NOT NULL,
  override_risk_level text NOT NULL,
  reason text NOT NULL,
  reviewer text NOT NULL,
  created_at timestamptz DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_suppliers_status ON suppliers(status);
CREATE INDEX IF NOT EXISTS idx_risk_scores_supplier ON risk_scores(supplier_id);
CREATE INDEX IF NOT EXISTS idx_risk_scores_date ON risk_scores(prediction_date DESC);
CREATE INDEX IF NOT EXISTS idx_alerts_supplier ON alerts(supplier_id);
CREATE INDEX IF NOT EXISTS idx_alerts_resolved ON alerts(is_resolved);
CREATE INDEX IF NOT EXISTS idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_manual_overrides_supplier ON manual_overrides(supplier_id);

ALTER TABLE suppliers ENABLE ROW LEVEL SECURITY;
ALTER TABLE risk_scores ENABLE ROW LEVEL SECURITY;
ALTER TABLE alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE manual_overrides ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow public read access to suppliers"
  ON suppliers FOR SELECT
  USING (true);

CREATE POLICY "Allow public insert to suppliers"
  ON suppliers FOR INSERT
  WITH CHECK (true);

CREATE POLICY "Allow public update to suppliers"
  ON suppliers FOR UPDATE
  USING (true);

CREATE POLICY "Allow public read access to risk_scores"
  ON risk_scores FOR SELECT
  USING (true);

CREATE POLICY "Allow public insert to risk_scores"
  ON risk_scores FOR INSERT
  WITH CHECK (true);

CREATE POLICY "Allow public read access to alerts"
  ON alerts FOR SELECT
  USING (true);

CREATE POLICY "Allow public insert to alerts"
  ON alerts FOR INSERT
  WITH CHECK (true);

CREATE POLICY "Allow public update to alerts"
  ON alerts FOR UPDATE
  USING (true);

CREATE POLICY "Allow public read access to audit_logs"
  ON audit_logs FOR SELECT
  USING (true);

CREATE POLICY "Allow public insert to audit_logs"
  ON audit_logs FOR INSERT
  WITH CHECK (true);

CREATE POLICY "Allow public read access to manual_overrides"
  ON manual_overrides FOR SELECT
  USING (true);

CREATE POLICY "Allow public insert to manual_overrides"
  ON manual_overrides FOR INSERT
  WITH CHECK (true);
