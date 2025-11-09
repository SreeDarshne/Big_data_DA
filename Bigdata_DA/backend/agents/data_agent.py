import csv
import json
from typing import List, Dict, Any
from datetime import datetime
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.supabase_client import get_client

class DataAgent:
    def __init__(self):
        self.client = get_client()
        self.supported_formats = ['csv', 'json', 'excel']

    def ingest_csv(self, file_path: str) -> Dict[str, Any]:
        try:
            suppliers = []
            with open(file_path, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    suppliers.append({
                        'supplier_code': row['supplier_code'],
                        'supplier_name': row['supplier_name'],
                        'country': row['country'],
                        'industry': row['industry'],
                        'financial_score': float(row['financial_score']),
                        'delivery_performance': float(row['delivery_performance']),
                        'compliance_score': float(row['compliance_score']),
                        'esg_score': float(row['esg_score']),
                        'market_reputation': float(row['market_reputation']),
                        'status': row.get('status', 'active'),
                        'created_at': row.get('created_at', datetime.now().isoformat())
                    })

            result = self.client.table('suppliers').upsert(
                suppliers,
                on_conflict='supplier_code'
            ).execute()

            self._log_audit('suppliers', None, 'bulk_import', {
                'count': len(suppliers),
                'source': file_path
            })

            return {
                'success': True,
                'imported': len(suppliers),
                'message': f'Successfully imported {len(suppliers)} suppliers'
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def ingest_json(self, data: List[Dict]) -> Dict[str, Any]:
        try:
            result = self.client.table('suppliers').upsert(
                data,
                on_conflict='supplier_code'
            ).execute()

            self._log_audit('suppliers', None, 'json_import', {
                'count': len(data)
            })

            return {
                'success': True,
                'imported': len(data),
                'message': f'Successfully imported {len(data)} suppliers'
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def ingest_from_api(self, api_data: List[Dict], source: str = 'external_api') -> Dict[str, Any]:
        return self.ingest_json(api_data)

    def fetch_suppliers(self, filters: Dict = None) -> List[Dict]:
        try:
            query = self.client.table('suppliers').select('*')

            if filters:
                if 'status' in filters:
                    query = query.eq('status', filters['status'])
                if 'country' in filters:
                    query = query.eq('country', filters['country'])
                if 'industry' in filters:
                    query = query.eq('industry', filters['industry'])

            result = query.execute()
            return result.data

        except Exception as e:
            print(f"Error fetching suppliers: {e}")
            return []

    def update_supplier(self, supplier_id: str, updates: Dict) -> Dict[str, Any]:
        try:
            updates['updated_at'] = datetime.now().isoformat()

            result = self.client.table('suppliers').update(updates).eq('id', supplier_id).execute()

            self._log_audit('suppliers', supplier_id, 'update', updates)

            return {
                'success': True,
                'message': 'Supplier updated successfully'
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _log_audit(self, entity_type: str, entity_id: str, action: str, changes: Dict):
        try:
            self.client.table('audit_logs').insert({
                'entity_type': entity_type,
                'entity_id': entity_id,
                'action': action,
                'user_id': 'system',
                'changes': changes,
                'timestamp': datetime.now().isoformat()
            }).execute()
        except Exception as e:
            print(f"Error logging audit: {e}")

if __name__ == '__main__':
    agent = DataAgent()
    result = agent.ingest_csv('data/supplier_sample.csv')
    print(result)
