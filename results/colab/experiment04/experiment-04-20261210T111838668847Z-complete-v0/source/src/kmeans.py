"""Reproducible sklearn K-Means adapter."""
import numpy as np
from sklearn.cluster import KMeans
from .contracts import BaseClusterer, ClusteringResult, validate_features

class KMeansClusterer(BaseClusterer):
    def __init__(self, n_clusters, random_state=42, *, init='k-means++', n_init=10, max_iter=300, tol=1e-4):
        super().__init__()
        if isinstance(n_clusters, bool) or not isinstance(n_clusters, (int,np.integer)) or n_clusters < 1:
            raise ValueError('n_clusters must be a positive integer.')
        self.n_clusters, self.random_state = n_clusters, random_state
        self.options = dict(init=init,n_init=n_init,max_iter=max_iter,tol=tol,algorithm='lloyd')
    def fit(self, X):
        """Fit with explicit initialization and convergence settings."""
        self.result_ = None
        X = validate_features(X)
        model = KMeans(n_clusters=self.n_clusters,random_state=self.random_state,**self.options).fit(X)
        self.result_ = ClusteringResult(model.labels_.astype(int),model.cluster_centers_,
            dict(self.options,n_clusters=self.n_clusters,random_state=self.random_state,inertia=float(model.inertia_),n_iter=int(model.n_iter_)))
        return self
