from sklearn.ensemble import IsolationForest
import numpy as np

# A simple mock model for demonstration
# In a real scenario, you'd train this on historical data and save the model using joblib/pickle
class FraudDetector:
    _instance = None
    
    @staticmethod
    def get_instance():
        if FraudDetector._instance is None:
            FraudDetector._instance = FraudDetector()
        return FraudDetector._instance

    def __init__(self):
        # Training data: [Area, Price]
        # Assume normal data is roughly linear: Price ~= Area * 1000
        # Anomalies are very cheap large lands or very expensive tiny lands
        X_train = np.array([
            [1000, 1000000], 
            [1200, 1200000],
            [2000, 2000000],
            [1500, 1500000],
            [500, 500000]
        ])
        self.clf = IsolationForest(random_state=42, contamination=0.1)
        self.clf.fit(X_train)

    def is_suspicious(self, area, price):
        try:
            area = float(area)
            price = float(price)
            # Predict returns -1 for outlier, 1 for inlier
            prediction = self.clf.predict([[area, price]])
            return prediction[0] == -1
        except Exception as e:
            print(f"ML Error: {e}")
            return False
