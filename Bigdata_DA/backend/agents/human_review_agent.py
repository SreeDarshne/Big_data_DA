import os
import sys
from typing import Dict, Any, List
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.supabase_client import get_client

class HumanReviewAgent:
    def __init__(self):
        self.client = get_client()

    def override_risk_score(self, supplier_id: str, new_risk_level: str,
                           reason: str, reviewer: str) -> Dict[str, Any]:
        try:
            scores_result = self.client.table('risk_scores')\
                .select('*')\
                .eq('supplier_id', supplier_id)\
                .order('prediction_date', desc=True)\
                .limit(1)\
                .execute()

            if not scores_result.data:
                return {
                    'success': False,
                    'error': 'No risk score found for this supplier'
                }

            original_score = scores_result.data[0]
            original_risk_level = original_score['risk_level']

            if new_risk_level not in ['Low', 'Medium', 'High']:
                return {
                    'success': False,
                    'error': 'Invalid risk level. Must be Low, Medium, or High'
                }

            override_record = {
                'supplier_id': supplier_id,
                'original_risk_level': original_risk_level,
                'override_risk_level': new_risk_level,
                'reason': reason,
                'reviewer': reviewer,
                'created_at': datetime.now().isoformat()
            }

            self.client.table('manual_overrides').insert(override_record).execute()

            new_score_record = {
                'supplier_id': supplier_id,
                'risk_level': new_risk_level,
                'risk_score': original_score['risk_score'],
                'prediction_date': datetime.now().isoformat(),
                'model_version': f"{original_score['model_version']}_manual_override",
                'shap_values': original_score.get('shap_values', {})
            }

            self.client.table('risk_scores').insert(new_score_record).execute()

            self._log_audit(supplier_id, 'risk_override', {
                'original_risk': original_risk_level,
                'new_risk': new_risk_level,
                'reason': reason,
                'reviewer': reviewer
            })

            return {
                'success': True,
                'message': f'Risk level overridden from {original_risk_level} to {new_risk_level}',
                'original_risk': original_risk_level,
                'new_risk': new_risk_level
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def update_supplier_metrics(self, supplier_id: str, updates: Dict,
                               reviewer: str, reason: str) -> Dict[str, Any]:
        try:
            supplier_result = self.client.table('suppliers')\
                .select('*')\
                .eq('id', supplier_id)\
                .maybeSingle()\
                .execute()

            if not supplier_result.data:
                return {
                    'success': False,
                    'error': 'Supplier not found'
                }

            original_data = supplier_result.data

            allowed_fields = [
                'financial_score',
                'delivery_performance',
                'compliance_score',
                'esg_score',
                'market_reputation',
                'status'
            ]

            filtered_updates = {k: v for k, v in updates.items() if k in allowed_fields}

            if not filtered_updates:
                return {
                    'success': False,
                    'error': 'No valid fields to update'
                }

            filtered_updates['updated_at'] = datetime.now().isoformat()

            self.client.table('suppliers').update(filtered_updates).eq('id', supplier_id).execute()

            self._log_audit(supplier_id, 'manual_update', {
                'updated_fields': list(filtered_updates.keys()),
                'original_values': {k: original_data.get(k) for k in filtered_updates.keys()},
                'new_values': filtered_updates,
                'reviewer': reviewer,
                'reason': reason
            })

            return {
                'success': True,
                'message': f'Updated {len(filtered_updates)} fields',
                'updated_fields': list(filtered_updates.keys())
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def get_override_history(self, supplier_id: str = None) -> List[Dict]:
        try:
            query = self.client.table('manual_overrides').select('*, suppliers(supplier_name, supplier_code)')

            if supplier_id:
                query = query.eq('supplier_id', supplier_id)

            result = query.order('created_at', desc=True).execute()

            return result.data

        except Exception as e:
            print(f"Error fetching override history: {e}")
            return []

    def approve_supplier(self, supplier_id: str, reviewer: str, notes: str = '') -> Dict[str, Any]:
        try:
            self.client.table('suppliers').update({
                'status': 'approved',
                'updated_at': datetime.now().isoformat()
            }).eq('id', supplier_id).execute()

            self._log_audit(supplier_id, 'approval', {
                'reviewer': reviewer,
                'notes': notes,
                'approved_at': datetime.now().isoformat()
            })

            return {
                'success': True,
                'message': 'Supplier approved'
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def flag_for_review(self, supplier_id: str, reason: str, flagged_by: str) -> Dict[str, Any]:
        try:
            alert = {
                'supplier_id': supplier_id,
                'alert_type': 'manual_review_required',
                'severity': 'High',
                'message': f'Flagged for manual review: {reason}',
                'is_resolved': False,
                'created_at': datetime.now().isoformat()
            }

            self.client.table('alerts').insert(alert).execute()

            self._log_audit(supplier_id, 'flagged_for_review', {
                'reason': reason,
                'flagged_by': flagged_by
            })

            return {
                'success': True,
                'message': 'Supplier flagged for manual review'
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _log_audit(self, supplier_id: str, action: str, changes: Dict):
        try:
            self.client.table('audit_logs').insert({
                'entity_type': 'supplier',
                'entity_id': supplier_id,
                'action': action,
                'user_id': changes.get('reviewer', 'system'),
                'changes': changes,
                'timestamp': datetime.now().isoformat()
            }).execute()
        except Exception as e:
            print(f"Error logging audit: {e}")

    def get_audit_trail(self, supplier_id: str = None, limit: int = 50) -> List[Dict]:
        try:
            query = self.client.table('audit_logs').select('*')

            if supplier_id:
                query = query.eq('entity_id', supplier_id)

            result = query.order('timestamp', desc=True).limit(limit).execute()

            return result.data

        except Exception as e:
            print(f"Error fetching audit trail: {e}")
            return []
