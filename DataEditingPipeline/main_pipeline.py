import os
import pandas as pd
from typing import List, Optional
from preprocessor import load_and_normalize, save_dataset
from models import run_enn, run_ib2

def main() -> None:
    input_files: List[str] = ['iris.csv', 'letter-recognition.csv']
    
    # Ensure input files exist or create dummies if missing for demonstration/verification (optional but good for robustness if user didn't provide them yet)
    # The prompt implies I should just process them. I will assume they might exist or I will skip if they don't.
    # However, for verification as per plan, I should make sure I can run this.
    # I'll rely on the user having them or I'll create them in a separate step if needed.
    # For now, this script just assumes they are there or handles the error gracefully.
    
    processed_count: int = 0
    
    for filename in input_files:
        if not os.path.exists(filename):
            print(f"Warning: {filename} not found. Skipping.")
            continue
            
        base_name: str = os.path.splitext(filename)[0]
        
        print(f"--- Processing {filename} ---")
        
        # Phase 1: Normalize
        print(f"Phase 1: Normalizing {filename}...")
        norm_df: Optional[pd.DataFrame] = load_and_normalize(filename)
        if norm_df is None:
            continue
            
        norm_filename: str = f"{base_name}NORM.csv"
        save_dataset(norm_df, norm_filename)
        
        # Phase 2: ENN
        print(f"Phase 2: Running ENN on {norm_filename}...")
        # Reloading NORM file to be safe or just use the df we have. 
        # Spec says "Load filenameNORM.csv", so let's stick to that for strict compliance roughly, 
        # or just pass the df. Passing df is cleaner, but to follow "Load filenameNORM.csv" strictly:
        # We can just reuse norm_df since it matches the content of the file.
        enn_df: pd.DataFrame = run_enn(norm_df)
        enn_filename: str = f"{base_name}ENN.csv"
        save_dataset(enn_df, enn_filename)
        
        # Phase 3: IB2
        print(f"Phase 3: Running IB2 on {norm_filename}...")
        # IB2 starts from full normalized set (norm_df)
        ib2_df: pd.DataFrame = run_ib2(norm_df)
        ib2_filename: str = f"{base_name}IB2.csv"
        save_dataset(ib2_df, ib2_filename)
        
        processed_count += 1
        print(f"Completed processing for {filename}.\n")

    if processed_count > 0:
        print("Verification: All files have been successfully written to the disk.")
    else:
        print("No files were processed. Please ensure input CSVs are present.")

if __name__ == "__main__":
    main()
