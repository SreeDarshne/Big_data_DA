import os
import sys
import numpy as np
from typing import List, Dict, Any
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.supabase_client import get_client
from models.risk_model import RiskModel

class ScoreAgent:
    def __init__(self):
        self.client = get_client()
        self.model = RiskModel()
        self.model_path = 'backend/models/trained_model.pkl'

        if os.path.exists(self.model_path):
            self.model.load_model(self.model_path)

    def train_model(self, suppliers: List[Dict] = None) -> Dict[str, Any]:
        if suppliers is None:
            result = self.client.table('suppliers').select('*').execute()
            suppliers = result.data

        if not suppliers or len(suppliers) < 10:
            return {
                'success': False,
                'error': 'Insufficient data for training (minimum 10 suppliers required)'
            }

        X, y = self._prepare_training_data(suppliers)

        train_result = self.model.train(X, y)

        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        self.model.save_model(self.model_path)

        return {
            'success': True,
            'message': f'Model trained successfully on {len(suppliers)} suppliers',
            'model_version': self.model.model_version,
            'feature_importance': self.model.get_feature_importance()
        }

    def _prepare_training_data(self, suppliers: List[Dict]) -> tuple:
        X = []
        y = []

        for supplier in suppliers:
            features = [
                float(supplier.get('financial_score', 50)),
                float(supplier.get('delivery_performance', 50)),
                float(supplier.get('compliance_score', 50)),
                float(supplier.get('esg_score', 50)),
                float(supplier.get('market_reputation', 50))
            ]

            avg_score = np.mean(features)
            if avg_score >= 70:
                risk_level = 0
            elif avg_score >= 50:
                risk_level = 1
            else:
                risk_level = 2

            X.append(features)
            y.append(risk_level)

        return np.array(X), np.array(y)

    def score_supplier(self, supplier_id: str) -> Dict[str, Any]:
        try:
            result = self.client.table('suppliers').select('*').eq('id', supplier_id).maybeSingle().execute()

            if not result.data:
                return {
                    'success': False,
                    'error': 'Supplier not found'
                }

            supplier = result.data

            features = np.array([[
                float(supplier.get('financial_score', 50)),
                float(supplier.get('delivery_performance', 50)),
                float(supplier.get('compliance_score', 50)),
                float(supplier.get('esg_score', 50)),
                float(supplier.get('market_reputation', 50))
            ]])

            if not self.model.is_trained:
                all_suppliers = self.client.table('suppliers').select('*').execute().data
                if len(all_suppliers) >= 10:
                    self.train_model(all_suppliers)
                else:
                    return self._simple_scoring(supplier, features[0])

            predictions, probabilities = self.model.predict(features)

            risk_levels = ['Low', 'Medium', 'High']
            predicted_risk = risk_levels[predictions[0]]
            risk_score = float(probabilities[0][predictions[0]])

            shap_contributions = self.model._calculate_simple_feature_contribution(features)

            score_record = {
                'supplier_id': supplier_id,
                'risk_level': predicted_risk,
                'risk_score': risk_score,
                'prediction_date': datetime.now().isoformat(),
                'model_version': self.model.model_version,
                'shap_values': shap_contributions[0] if shap_contributions else {}
            }

            self.client.table('risk_scores').insert(score_record).execute()

            return {
                'success': True,
                'supplier_id': supplier_id,
                'risk_level': predicted_risk,
                'risk_score': risk_score,
                'feature_contributions': shap_contributions[0] if shap_contributions else {},
                'feature_importance': self.model.get_feature_importance()
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _simple_scoring(self, supplier: Dict, features: np.ndarray) -> Dict[str, Any]:
        avg_score = np.mean(features)

        if avg_score >= 70:
            risk_level = 'Low'
            risk_score = 0.2
        elif avg_score >= 50:
            risk_level = 'Medium'
            risk_score = 0.5
        else:
            risk_level = 'High'
            risk_score = 0.8

        score_record = {
            'supplier_id': supplier['id'],
            'risk_level': risk_level,
            'risk_score': risk_score,
            'prediction_date': datetime.now().isoformat(),
            'model_version': 'simple_v1.0',
            'shap_values': {}
        }

        self.client.table('risk_scores').insert(score_record).execute()

        return {
            'success': True,
            'supplier_id': supplier['id'],
            'risk_level': risk_level,
            'risk_score': risk_score,
            'message': 'Simple scoring method used (insufficient data for ML model)'
        }

    def batch_score(self, supplier_ids: List[str] = None) -> Dict[str, Any]:
        if supplier_ids is None:
            result = self.client.table('suppliers').select('id').execute()
            supplier_ids = [s['id'] for s in result.data]

        results = []
        for supplier_id in supplier_ids:
            score_result = self.score_supplier(supplier_id)
            results.append(score_result)

        successful = sum(1 for r in results if r.get('success'))

        return {
            'success': True,
            'total': len(results),
            'successful': successful,
            'results': results
        }

    def get_risk_history(self, supplier_id: str, limit: int = 10) -> List[Dict]:
        try:
            result = self.client.table('risk_scores')\
                .select('*')\
                .eq('supplier_id', supplier_id)\
                .order('prediction_date', desc=True)\
                .limit(limit)\
                .execute()

            return result.data

        except Exception as e:
            print(f"Error fetching risk history: {e}")
            return []
