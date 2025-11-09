import httpx
from typing import Dict, Any, Optional
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.supabase_client import get_client

class EnrichmentAgent:
    def __init__(self):
        self.client = get_client()
        self.timeout = 10.0

    async def enrich_supplier_data(self, supplier_id: str, supplier_code: str) -> Dict[str, Any]:
        enriched_data = {}

        market_data = await self._fetch_market_data(supplier_code)
        if market_data:
            enriched_data['market_data'] = market_data

        financial_data = await self._fetch_financial_data(supplier_code)
        if financial_data:
            enriched_data['financial_data'] = financial_data

        compliance_data = await self._fetch_compliance_data(supplier_code)
        if compliance_data:
            enriched_data['compliance_data'] = compliance_data

        return enriched_data

    async def _fetch_market_data(self, supplier_code: str) -> Optional[Dict]:
        try:
            return {
                'source': 'simulated_market_api',
                'market_sentiment': 'positive',
                'news_count': 15,
                'last_updated': '2025-11-09'
            }
        except Exception as e:
            print(f"Error fetching market data: {e}")
            return None

    async def _fetch_financial_data(self, supplier_code: str) -> Optional[Dict]:
        try:
            return {
                'source': 'simulated_financial_api',
                'credit_rating': 'A',
                'revenue_trend': 'stable',
                'last_updated': '2025-11-09'
            }
        except Exception as e:
            print(f"Error fetching financial data: {e}")
            return None

    async def _fetch_compliance_data(self, supplier_code: str) -> Optional[Dict]:
        try:
            return {
                'source': 'simulated_compliance_api',
                'certifications': ['ISO9001', 'ISO14001'],
                'violations': 0,
                'last_audit': '2025-08-15'
            }
        except Exception as e:
            print(f"Error fetching compliance data: {e}")
            return None

    def enrich_supplier_sync(self, supplier_id: str, supplier_code: str) -> Dict[str, Any]:
        return {
            'market_data': {
                'source': 'simulated_market_api',
                'market_sentiment': 'positive',
                'news_count': 15,
                'last_updated': '2025-11-09'
            },
            'financial_data': {
                'source': 'simulated_financial_api',
                'credit_rating': 'A',
                'revenue_trend': 'stable',
                'last_updated': '2025-11-09'
            },
            'compliance_data': {
                'source': 'simulated_compliance_api',
                'certifications': ['ISO9001', 'ISO14001'],
                'violations': 0,
                'last_audit': '2025-08-15'
            }
        }

    def batch_enrich(self, supplier_ids: list) -> Dict[str, Any]:
        results = {}
        for supplier_id in supplier_ids:
            results[supplier_id] = self.enrich_supplier_sync(supplier_id, f"SUP{supplier_id}")

        return {
            'success': True,
            'enriched_count': len(results),
            'results': results
        }
