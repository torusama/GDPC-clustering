"""Save clustering plots without changing the fitted feature space."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from .contracts import validate_features


def plot_clusters(X, labels, output):
    """Save 2-D scatter; PCA is for display only, noise is shown separately."""
    X=validate_features(X)
    labels=np.asarray(labels)
    if labels.ndim!=1 or len(labels)!=len(X):
        raise ValueError('Labels must align with X.')
    projection=X
    title='Clustering'
    if X.shape[1]>2:
        projection=PCA(n_components=2,random_state=42).fit_transform(X)
        title+=' (PCA projection)'
    elif X.shape[1]==1:
        projection=np.column_stack([X[:,0],np.zeros(len(X))])
        title+=' (one feature)'
    fig,ax=plt.subplots()
    for label in np.unique(labels):
        mask=labels==label
        ax.scatter(*projection[mask,:2].T,s=12,label='Noise' if label==-1 else f'Cluster {label}',marker='x' if label==-1 else 'o')
    ax.set(title=title,xlabel='Component 1' if X.shape[1]>2 else 'Feature 1',ylabel='Component 2' if X.shape[1]>2 else 'Feature 2')
    ax.legend()
    output=Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=160,bbox_inches='tight')
    plt.close(fig)
    return output
