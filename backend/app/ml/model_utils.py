"""Custom estimator used during training in the notebook.

The saved bundle (smartpatient_app_bundle.joblib) was pickled while this class
lived in the notebook's ``__main__`` namespace, so it must be importable when
the bundle is loaded. See ``predictor.load_bundle``.
"""
import numpy as np
from scipy.special import expit
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.svm import LinearSVC


class LinearSVMProbability(ClassifierMixin, BaseEstimator):
    """LinearSVC whose decision score is squashed with a sigmoid.

    The output is a probability-LIKE score, NOT a calibrated probability.
    """

    def __init__(self, C=1.0, class_weight="balanced", max_iter=5000, random_state=42):
        self.C = C
        self.class_weight = class_weight
        self.max_iter = max_iter
        self.random_state = random_state

    def fit(self, X, y):
        self.model_ = LinearSVC(
            C=self.C,
            class_weight=self.class_weight,
            max_iter=self.max_iter,
            random_state=self.random_state,
        )
        self.model_.fit(X, y)
        self.classes_ = self.model_.classes_
        return self

    def decision_function(self, X):
        return self.model_.decision_function(X)

    def predict_proba(self, X):
        positive = expit(self.decision_function(X))
        return np.column_stack([1 - positive, positive])

    def predict(self, X):
        return self.model_.predict(X)
