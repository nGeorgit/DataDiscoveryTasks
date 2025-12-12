import pandas as pd
import numpy as np
from typing import List, Any
from utils import predict_classification, get_neighbors

def run_enn(df: pd.DataFrame) -> pd.DataFrame:
    """
    Implements Edited Nearest Neighbor (ENN) algorithm.
    params:
        df: normalized pandas DataFrame
    returns:
        reduced pandas DataFrame
    """
    # Separate features and labels for optimization
    X: np.ndarray = df.iloc[:, :-1].values.astype(float)
    y: np.ndarray = df.iloc[:, -1].values
    
    indices_to_remove: List[int] = []
    
    print("Running ENN (Optimized)...")
    
    # For Leave-One-Out (k=3), we can find k+1 nearest neighbors in the FULL set.
    # The nearest neighbor will always be the point itself (distance 0).
    # So we take neighbors [1:k+1].
    k_enn = 3
    
    # Vectorized distance calculation for all points at once might be too heavy for memory if N is huge (20k x 20k matrix = 400M floats = 3.2GB).
    # 20k rows is manageable but let's stick to row-by-row query against full set to be safe on memory,
    # but using the optimized 'get_neighbors' which does 1 vs All using broadcasting.
    
    for i in range(len(X)):
        instance = X[i]
        actual_class = y[i]
        
        # We need neighbors from the training set S excluding x.
        # Strategically: search in S (full), get k+1 neighbors.
        # The first one should be x itself (index i) with dist 0.
        # We start looking from index 1.
        
        # Optimization: We can't use 'predict_classification' directly because it abstracts neighbor finding.
        # We use 'get_neighbors' directly here.
        
        # Find k+1 neighbors in full X, y
        # Note: neighbors return value is just classes. We need to be careful if we rely on distance 0 check.
        # However, `get_neighbors` in utils computes distances. 
        # If we passed X (including x), distance(x, x) is 0.
        # Simple Logic: Get k+1 neighbors. If the first one is the same class (it is x itself), ignore it.
        # Wait, get_neighbors returns labels. We can't identify if it is x itself just by label.
        # But geometrically, dist(x,x) is 0. With unique points, x is its own nearest.
        # With duplicates, it might be another point. But Leave-One-Out means we remove ONE instance.
        # If there are duplicates, removing one leaves the others.
        # So "Nearest k neighbors in (S - {x})" is effectively "Nearest k+1 in S, removing the x match".
        
        # Let's modify get_neighbors slightly for this customized usage or handle it here.
        # For simplicity/speed: calculate distances to all, sort.
        # Re-implementing specific step here for ENN efficiency:
        
        diff = X - instance
        dists = np.linalg.norm(diff, axis=1)
        
        # We want indices. We need to exclude index 'i'.
        # Set distance to infinity for self so it moves to end
        dists[i] = np.inf
        
        idx = np.argsort(dists)[:k_enn]
        neighbor_labels = y[idx]
        
        from collections import Counter
        most_common = Counter(neighbor_labels).most_common(1)
        predicted_class = most_common[0][0]
        
        if predicted_class != actual_class:
            indices_to_remove.append(i)
            
    # Construct final dataset S'
    df_reduced: pd.DataFrame = df.drop(index=indices_to_remove).reset_index(drop=True)
    
    return df_reduced

def run_ib2(df: pd.DataFrame) -> pd.DataFrame:
    """
    Implements Instance-Based 2 (IB2) algorithm.
    params:
        df: normalized pandas DataFrame
    returns:
        reduced pandas DataFrame
    """
    X: np.ndarray = df.iloc[:, :-1].values.astype(float)
    y: np.ndarray = df.iloc[:, -1].values
    
    # Initialize Store with the first instance
    # Store indices to reconstruct dataframe later
    store_indices: List[int] = [0]
    
    # We maintain parallel arrays for Store to use vectorized operations
    store_X: List[np.ndarray] = [X[0]]
    store_y: List[Any] = [y[0]]
    
    print("Running IB2 (Optimized)...")
    # Iterate through remaining instances
    for i in range(1, len(X)):
        instance = X[i]
        actual_class = y[i]
        
        # Classify using 1-NN specifically within Store
        # Currently Store is small, grows over time.
        # We can convert list to array for vectorized search
        current_store_X = np.array(store_X)
        current_store_y = np.array(store_y)
        
        predicted_class = predict_classification(current_store_X, current_store_y, instance, k=1)
        
        if predicted_class != actual_class:
            # Prediction incorrect -> Add to Store
            store_indices.append(i)
            store_X.append(instance)
            store_y.append(actual_class)
        
        # If correct -> Discard (do nothing)
        
    # Convert store back to DataFrame using indices
    df_reduced: pd.DataFrame = df.iloc[store_indices].reset_index(drop=True)
    
    return df_reduced
