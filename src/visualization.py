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


# draw the decision graph from an existing DPC result without refitting.
def plot_dpc_decision_graph(result, output=None, annotate=False, color_by_cluster=False):
    """Return (figure, axes) showing rho versus delta from a DPC result.

    Args:
        result: Fitted DPC ClusteringResult with rho/delta (n,) and center indices.
        output: Optional image path; parent directories are created as needed.
        annotate: Label sample indices for at most 100 samples.
        color_by_cluster: Color sample markers using the existing labels.
    Returns:
        Matplotlib figure and axes, suitable for notebook display. The caller
        closes the figure after use, including when output is supplied.
    """
    if result is None:
        raise ValueError('A fitted DPC result is required.')
    metadata = result.metadata
    if not all(key in metadata for key in ('rho', 'delta', 'center_indices')):
        raise ValueError('The result must contain DPC decision diagnostics.')
    density = np.asarray(metadata['rho'], dtype=float)
    separation = np.asarray(metadata['delta'], dtype=float)
    centers = np.asarray(metadata['center_indices'], dtype=int)
    sample_count = len(result.labels)
    if density.shape != (sample_count,) or separation.shape != (sample_count,):
        raise ValueError('DPC diagnostics must align with the result labels.')
    if not np.isfinite(density).all() or not np.isfinite(separation).all():
        raise ValueError('DPC diagnostics must be finite.')
    if centers.ndim != 1 or np.any(centers < 0) or np.any(centers >= sample_count):
        raise ValueError('Center indices must refer to input samples.')
    figure, axes = plt.subplots()
    colors = 'steelblue'
    if color_by_cluster:
        colors = result.labels
    axes.scatter(density, separation, c=colors, s=20, label='Samples')
    axes.scatter(
        density[centers], separation[centers],
        color='crimson', marker='*', s=160, label='Selected centers', zorder=3,
    )
    if annotate and sample_count <= 100:
        for index in range(sample_count):
            axes.annotate(str(index), (density[index], separation[index]),
                          xytext=(4, 4), textcoords='offset points')
    axes.set(title='DPC decision graph', xlabel='Local density (rho)',
             ylabel='Separation distance (delta)')
    axes.legend()
    if output is not None:
        output = Path(output)
        output.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(output, dpi=160, bbox_inches='tight')
    return figure, axes
