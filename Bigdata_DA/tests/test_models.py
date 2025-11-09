import pytest
import numpy as np
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'backend'))

from models.risk_model import RiskModel

def test_risk_model_initialization():
    model = RiskModel()
    assert model is not None
    assert model.model_version == 'v1.0'
    assert len(model.feature_names) == 5
    assert not model.is_trained

def test_risk_model_feature_names():
    model = RiskModel()
    expected_features = [
        'financial_score',
        'delivery_performance',
        'compliance_score',
        'esg_score',
        'market_reputation'
    ]
    assert model.feature_names == expected_features

def test_risk_model_training():
    model = RiskModel()

    X = np.random.rand(50, 5) * 100
    y = np.random.choice([0, 1, 2], size=50)

    result = model.train(X, y)

    assert result['success'] is True
    assert model.is_trained is True
    assert result['model_version'] == 'v1.0'
    assert result['n_samples'] == 50

def test_risk_model_prediction():
    model = RiskModel()

    X_train = np.random.rand(50, 5) * 100
    y_train = np.random.choice([0, 1, 2], size=50)
    model.train(X_train, y_train)

    X_test = np.random.rand(10, 5) * 100
    predictions, probabilities = model.predict(X_test)

    assert len(predictions) == 10
    assert len(probabilities) == 10
    assert all(p in [0, 1, 2] for p in predictions)
    assert all(len(prob) == 3 for prob in probabilities)

def test_risk_model_feature_importance():
    model = RiskModel()

    X = np.random.rand(50, 5) * 100
    y = np.random.choice([0, 1, 2], size=50)
    model.train(X, y)

    importance = model.get_feature_importance()

    assert importance is not None
    assert len(importance) == 5
    assert all(feature in importance for feature in model.feature_names)
    assert all(0 <= value <= 1 for value in importance.values())

def test_risk_model_untrained_prediction():
    model = RiskModel()
    X = np.random.rand(10, 5) * 100

    with pytest.raises(ValueError, match="Model must be trained before prediction"):
        model.predict(X)

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
