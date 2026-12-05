"""Fuzzy C-Means with stable normalized membership updates."""
import numpy as np
from scipy.spatial.distance import cdist
from .contracts import BaseClusterer, ClusteringResult, validate_features

class FCM(BaseClusterer):
    def __init__(self,n_clusters,m=2.,max_iter=300,tol=1e-5,random_state=42):
        super().__init__()
        if isinstance(n_clusters,bool) or not isinstance(n_clusters,(int,np.integer)) or n_clusters<1 or not np.isfinite(m) or m<=1 or not isinstance(max_iter,int) or max_iter<1 or not np.isfinite(tol) or tol<=0:
            raise ValueError('Invalid FCM configuration.')
        self.n_clusters,self.m,self.max_iter,self.tol,self.random_state=n_clusters,m,max_iter,tol,random_state
    def fit(self,X):
        """Minimize fuzzy objective; coincident centers share membership equally."""
        self.result_=None
        X=validate_features(X)
        if self.n_clusters>len(X):
            raise ValueError('n_clusters cannot exceed sample count.')
        U=np.random.default_rng(self.random_state).random((len(X),self.n_clusters))
        U/=U.sum(axis=1,keepdims=True)
        history=[]
        converged=False
        for iteration in range(1,self.max_iter+1):
            weights=U**self.m
            mass=weights.sum(axis=0)
            if np.any(mass==0):
                raise FloatingPointError('FCM cluster lost all membership mass.')
            centers=weights.T@X/mass[:,None]
            distances=cdist(X,centers)
            zeros=distances==0
            has_zero=zeros.any(axis=1)
            updated=np.empty_like(U)
            updated[has_zero]=zeros[has_zero]/zeros[has_zero].sum(axis=1,keepdims=True)
            nonzero=distances[~has_zero]
            logweight=-2/(self.m-1)*np.log(nonzero)
            logweight-=logweight.max(axis=1,keepdims=True)
            values=np.exp(logweight)
            updated[~has_zero]=values/values.sum(axis=1,keepdims=True)
            history.append(float(np.sum(updated**self.m*distances**2)))
            change=np.max(abs(updated-U))
            U=updated
            if change<=self.tol:
                converged=True
                break
        weights=U**self.m
        centers=weights.T@X/weights.sum(axis=0)[:,None]
        self.result_=ClusteringResult(U.argmax(axis=1).astype(int),centers,{
            'membership':U.tolist(),'n_iter':iteration,'converged':converged,
            'objective_history':history,'m':self.m,'tol':self.tol,
            'max_iter':self.max_iter,'random_state':self.random_state})
        return self
