import os
import sys
from typing import List, Dict, Any
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.supabase_client import get_client

class MonitorAgent:
    def __init__(self):
        self.client = get_client()
        self.thresholds = {
            'financial_score': 40,
            'delivery_performance': 50,
            'compliance_score': 60,
            'esg_score': 45,
            'market_reputation': 50
        }
        self.critical_threshold = 30

    def monitor_suppliers(self) -> Dict[str, Any]:
        try:
            result = self.client.table('suppliers').select('*').eq('status', 'active').execute()
            suppliers = result.data

            alerts_generated = []

            for supplier in suppliers:
                supplier_alerts = self._check_supplier_metrics(supplier)
                alerts_generated.extend(supplier_alerts)

            return {
                'success': True,
                'suppliers_monitored': len(suppliers),
                'alerts_generated': len(alerts_generated),
                'alerts': alerts_generated
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _check_supplier_metrics(self, supplier: Dict) -> List[Dict]:
        alerts = []

        metrics = {
            'financial_score': supplier.get('financial_score', 0),
            'delivery_performance': supplier.get('delivery_performance', 0),
            'compliance_score': supplier.get('compliance_score', 0),
            'esg_score': supplier.get('esg_score', 0),
            'market_reputation': supplier.get('market_reputation', 0)
        }

        for metric_name, value in metrics.items():
            if value < self.critical_threshold:
                alert = self._create_alert(
                    supplier['id'],
                    f'{metric_name}_critical',
                    'Critical',
                    f"{metric_name.replace('_', ' ').title()} is critically low: {value}"
                )
                alerts.append(alert)

            elif value < self.thresholds.get(metric_name, 50):
                alert = self._create_alert(
                    supplier['id'],
                    f'{metric_name}_low',
                    'High',
                    f"{metric_name.replace('_', ' ').title()} is below threshold: {value}"
                )
                alerts.append(alert)

        avg_score = sum(metrics.values()) / len(metrics)
        if avg_score < 40:
            alert = self._create_alert(
                supplier['id'],
                'overall_risk_high',
                'Critical',
                f"Overall supplier performance is critically low: {avg_score:.2f}"
            )
            alerts.append(alert)

        elif avg_score < 55:
            alert = self._create_alert(
                supplier['id'],
                'overall_risk_medium',
                'High',
                f"Overall supplier performance needs attention: {avg_score:.2f}"
            )
            alerts.append(alert)

        return alerts

    def _create_alert(self, supplier_id: str, alert_type: str, severity: str, message: str) -> Dict:
        existing = self.client.table('alerts')\
            .select('*')\
            .eq('supplier_id', supplier_id)\
            .eq('alert_type', alert_type)\
            .eq('is_resolved', False)\
            .execute()

        if existing.data:
            return {
                'supplier_id': supplier_id,
                'alert_type': alert_type,
                'status': 'existing'
            }

        alert = {
            'supplier_id': supplier_id,
            'alert_type': alert_type,
            'severity': severity,
            'message': message,
            'is_resolved': False,
            'created_at': datetime.now().isoformat()
        }

        result = self.client.table('alerts').insert(alert).execute()

        return {
            'supplier_id': supplier_id,
            'alert_type': alert_type,
            'severity': severity,
            'status': 'created'
        }

    def get_active_alerts(self, severity: str = None) -> List[Dict]:
        try:
            query = self.client.table('alerts')\
                .select('*, suppliers(supplier_name, supplier_code)')\
                .eq('is_resolved', False)

            if severity:
                query = query.eq('severity', severity)

            result = query.order('created_at', desc=True).execute()

            return result.data

        except Exception as e:
            print(f"Error fetching alerts: {e}")
            return []

    def resolve_alert(self, alert_id: str, resolved_by: str = 'system') -> Dict[str, Any]:
        try:
            result = self.client.table('alerts').update({
                'is_resolved': True,
                'resolved_at': datetime.now().isoformat(),
                'resolved_by': resolved_by
            }).eq('id', alert_id).execute()

            return {
                'success': True,
                'message': 'Alert resolved successfully'
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def get_alert_statistics(self) -> Dict[str, Any]:
        try:
            all_alerts = self.client.table('alerts').select('*').execute().data

            active_alerts = [a for a in all_alerts if not a['is_resolved']]
            resolved_alerts = [a for a in all_alerts if a['is_resolved']]

            severity_counts = {}
            for alert in active_alerts:
                severity = alert['severity']
                severity_counts[severity] = severity_counts.get(severity, 0) + 1

            return {
                'total_alerts': len(all_alerts),
                'active_alerts': len(active_alerts),
                'resolved_alerts': len(resolved_alerts),
                'severity_breakdown': severity_counts
            }

        except Exception as e:
            print(f"Error fetching alert statistics: {e}")
            return {}
