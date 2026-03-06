import pandas as pd
import numpy as np

# Read the CSV file
df = pd.read_csv('MyData/ictal_preictal_metadata.csv')

# Separate into two groups based on the ictal column
ones = df[df['ictal'] == 1]
zeros = df[df['ictal'] == 0]

# Randomly sample half from each group
ones_sample = ones.sample(frac=0.5, random_state=42)
zeros_sample = zeros.sample(frac=0.5, random_state=42)

# Combine the samples
result = pd.concat([ones_sample, zeros_sample])

# Sort by index to maintain some order (optional)
result = result.sort_index()

# Write to a new CSV file
result.to_csv('MyData/ictal_preictal_metadata_reduced.csv', index=False)

print(f"Original file had {len(df)} rows")
print(f"Reduced file has {len(result)} rows")
print(f"Removed {len(df) - len(result)} rows")