import os
import json
import pickle
from typing import Dict, List, Tuple
import numpy as np

class RiskModel:
    def __init__(self):
        self.feature_names = [
            'financial_score',
            'delivery_performance',
            'compliance_score',
            'esg_score',
            'market_reputation'
        ]
        self.model_version = 'v1.0'
        self.model = None
        self.is_trained = False

    def train(self, X: np.ndarray, y: np.ndarray):
        from sklearn.ensemble import RandomForestClassifier

        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced'
        )

        self.model.fit(X, y)
        self.is_trained = True

        return {
            'success': True,
            'model_version': self.model_version,
            'n_samples': len(X)
        }

    def predict(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")

        predictions = self.model.predict(X)
        probabilities = self.model.predict_proba(X)

        return predictions, probabilities

    def get_feature_importance(self) -> Dict[str, float]:
        if not self.is_trained:
            return {}

        importances = self.model.feature_importances_
        return dict(zip(self.feature_names, importances.tolist()))

    def calculate_shap_values(self, X: np.ndarray, sample_size: int = 100):
        try:
            import shap

            if not self.is_trained:
                return None

            if len(X) > sample_size:
                indices = np.random.choice(len(X), sample_size, replace=False)
                X_sample = X[indices]
            else:
                X_sample = X

            explainer = shap.TreeExplainer(self.model)
            shap_values = explainer.shap_values(X_sample)

            return {
                'shap_values': shap_values,
                'base_values': explainer.expected_value,
                'feature_names': self.feature_names
            }

        except ImportError:
            return self._calculate_simple_feature_contribution(X)

    def _calculate_simple_feature_contribution(self, X: np.ndarray):
        if not self.is_trained:
            return None

        importances = self.model.feature_importances_

        contributions = []
        for sample in X:
            sample_contributions = {}
            for i, (feature, importance) in enumerate(zip(self.feature_names, importances)):
                normalized_value = (sample[i] - 50) / 50
                contribution = normalized_value * importance
                sample_contributions[feature] = float(contribution)
            contributions.append(sample_contributions)

        return contributions

    def save_model(self, path: str):
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")

        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump(self.model, f)

    def load_model(self, path: str):
        if not os.path.exists(path):
            return False

        with open(path, 'rb') as f:
            self.model = pickle.load(f)
        self.is_trained = True
        return True
