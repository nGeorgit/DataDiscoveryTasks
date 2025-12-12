import numpy as np
from collections import Counter
from typing import List, Union, Tuple, Any

# Define a type alias for easy reading
Vector = Union[np.ndarray, List[float]]

def euclidean_distance(row1: Vector, row2: Vector) -> float:
    """
    Calculates the Euclidean distance between two vectors.
    Assumes row1 and row2 are numpy arrays or lists.
    """
    row1_arr: np.ndarray = np.array(row1)
    row2_arr: np.ndarray = np.array(row2)
    return float(np.linalg.norm(row1_arr - row2_arr))

def get_neighbors(X_train: np.ndarray, y_train: np.ndarray, test_instance: np.ndarray, k: int) -> List[Any]:
    """
    Finds the k nearest neighbors for a test instance using vectorized operations.
    
    X_train: numpy array of features (N x D).
    y_train: numpy array of class labels (N).
    test_instance: numpy array (vector) representing the query instance features.
    k: number of neighbors.
    
    Returns: list of class labels of the k nearest neighbors.
    """
    # Vectorized Euclidean Distance: ||X - q||
    # Calculate difference between all training points and the test instance
    diff: np.ndarray = X_train - test_instance
    
    # Calculate norms (distances)
    dists: np.ndarray = np.linalg.norm(diff, axis=1)
    
    # Get indices of k smallest distances
    idx: np.ndarray = np.argsort(dists)[:k]
    
    # Get the class labels for these indices
    neighbors: List[Any] = y_train[idx].tolist()
        
    return neighbors

def predict_classification(X_train: np.ndarray, y_train: np.ndarray, test_instance: np.ndarray, k: int) -> Any:
    """
    Predicts the class of test_instance using k-NN on training_data.
    """
    neighbors: List[Any] = get_neighbors(X_train, y_train, test_instance, k)
    most_common = Counter(neighbors).most_common(1)
    # If tie, most_common returns one of them. For strict correctness in ties one might need a rule, 
    # but Counter defaults are usually acceptable for this level.
    if not most_common:
        return None # Should not happen if k > 0
    return most_common[0][0]
