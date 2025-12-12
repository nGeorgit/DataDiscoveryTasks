import pandas as pd
import numpy as np
from typing import Optional

def load_and_normalize(filepath: str) -> Optional[pd.DataFrame]:
    """
    Reads a CSV file, normalizes numerical features using Min-Max scaling,
    and returns the normalized dataframe.
    Assumes the last column is the Class Label.
    """
    try:
        df: pd.DataFrame = pd.read_csv(filepath)
    except FileNotFoundError:
        print(f"Error: File not found at {filepath}")
        return None

    # Separate features and class label
    # Assuming last column is class
    if df.shape[1] < 2:
        print("Error: Dataset needs at least one feature and one class column.")
        return df

    features: pd.DataFrame = df.iloc[:, :-1]
    class_label: pd.Series = df.iloc[:, -1]

    # Min-Max Normalization
    # Only apply to numerical columns. 
    # specification says "Parse the file assuming all columns are numerical except the last column"
    # So we can treat features as numeric.
    
    # Avoid modifying the original features dataframe in place if we want to be safe, 
    # but here we'll create a new one.
    normalized_features: pd.DataFrame = features.copy()
    
    for col in normalized_features.columns:
        min_val: float = normalized_features[col].min()
        max_val: float = normalized_features[col].max()
        
        if max_val == min_val:
            # Handle edge case: max == min to avoid division by zero.
            # If all values are the same, x_new can be 0 (or 0.5, or whatever, usually 0 or keeping original if 0-1 range doesn't matter much here but 0 is standard standardization for constant)
            # The formula is (x - min) / (max - min). If max == min, denominator is 0.
            # We will set the column to 0.0 as a safe default for having no variance.
            normalized_features[col] = 0.0
        else:
            normalized_features[col] = (normalized_features[col] - min_val) / (max_val - min_val)

    # Reassemble
    normalized_df: pd.DataFrame = pd.concat([normalized_features, class_label], axis=1)
    
    return normalized_df

def save_dataset(df: Optional[pd.DataFrame], filepath: str) -> None:
    """
    Saves the dataframe to a CSV file.
    """
    if df is not None:
        df.to_csv(filepath, index=False)
        print(f"Saved normalized data to {filepath}")
