import os
import pandas as pd

# Paths
input_csv = 'MyData/Dataset1_Removed_Missing.csv'
processed_dir = 'MyData/processed_labels_pose'
metadata_csv = 'MyData/metadata.csv'

# Read original dataset
orig_df = pd.read_csv(input_csv)
orig_df = orig_df.dropna(subset=['Mouse ID'])

# Add processed filename column
orig_df['processed_filename'] = orig_df['Mouse ID'].apply(lambda x: f"{x}_processed.csv")

# Save full metadata
orig_df.to_csv(metadata_csv, index=False)
print(f"Full metadata saved to {metadata_csv}")

# Ask user for label to keep
label_col = input("Enter the column name to keep (from Dataset1_Removed_Missing.csv): ")

# Drop all columns except processed_filename and the user input column
if label_col not in orig_df.columns:
    raise ValueError(f"Column '{label_col}' not found in dataset.")

reduced_df = orig_df[['processed_filename', label_col]].copy()

# Edge case for 'Score' column
if label_col == 'Score':
    reduced_df[label_col] = reduced_df[label_col].apply(lambda x: 0 if x < 7 else 1)
    reduced_df.rename(columns={label_col: 'Fatal'}, inplace=True)

# Edge case for 'Sex' column
if label_col == 'Sex':
    reduced_df[label_col] = reduced_df[label_col].apply(lambda x: 1 if x == 'M' else 0)

reduced_csv = f'MyData/metadata_reduced_{label_col}.csv'
reduced_df.to_csv(reduced_csv, index=False)
print(f"Reduced metadata saved to {reduced_csv}")
