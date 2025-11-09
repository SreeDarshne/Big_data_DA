import pytest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'backend'))

from agents.data_agent import DataAgent
from agents.score_agent import ScoreAgent
from agents.monitor_agent import MonitorAgent
from agents.enrichment_agent import EnrichmentAgent

def test_data_agent_initialization():
    agent = DataAgent()
    assert agent is not None
    assert agent.supported_formats == ['csv', 'json', 'excel']

def test_score_agent_initialization():
    agent = ScoreAgent()
    assert agent is not None
    assert agent.model is not None

def test_monitor_agent_initialization():
    agent = MonitorAgent()
    assert agent is not None
    assert agent.thresholds is not None
    assert 'financial_score' in agent.thresholds

def test_enrichment_agent_initialization():
    agent = EnrichmentAgent()
    assert agent is not None
    assert agent.timeout == 10.0

def test_monitor_agent_thresholds():
    agent = MonitorAgent()
    assert agent.thresholds['financial_score'] == 40
    assert agent.thresholds['delivery_performance'] == 50
    assert agent.critical_threshold == 30

def test_enrichment_agent_sync_method():
    agent = EnrichmentAgent()
    result = agent.enrich_supplier_sync('test_id', 'SUP00001')

    assert result is not None
    assert 'market_data' in result
    assert 'financial_data' in result
    assert 'compliance_data' in result

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
