import os, numpy as np
from joblib import dump, load
from sklearn.linear_model import SGDRegressor

class FeedbackTrainer:
    def __init__(self, model_path="app/models/user_profile_model.pkl"):
        self.model_path = model_path
        self.model = self._load_model()

    def _load_model(self):
        if os.path.exists(self.model_path):
            return load(self.model_path)
        return SGDRegressor(max_iter=1000, tol=1e-3)

    def record_feedback(self, vector, rating):
        X, y = np.array(vector).reshape(1, -1), np.array([rating])
        self.model.partial_fit(X, y)
        dump(self.model, self.model_path)

    def personalized_score(self, vector):
        X = np.array(vector).reshape(1, -1)
        return float(self.model.predict(X)[0])
