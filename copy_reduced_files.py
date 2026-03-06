import pandas as pd
import os
import shutil

# Read the reduced metadata file
reduced_path = 'MyData/ictal_preictal_metadata_reduced.csv'
df = pd.read_csv(reduced_path)

# Define source directories
processed_dir = 'MyData/processed_labels_pose'
preictal_dir = 'MyData/processed_labels_pose_preictal'

# Destination directory
dest_dir = 'MyData/reduced_files'
if not os.path.exists(dest_dir):
    os.makedirs(dest_dir)

missing = []
for fname in df['processed_filename']:
    if fname.endswith('_processed.csv'):
        src = os.path.join(processed_dir, fname)
    elif fname.endswith('_preictal.csv'):
        src = os.path.join(preictal_dir, fname)
    else:
        # fallback: try both
        src = os.path.join(processed_dir, fname)
        if not os.path.exists(src):
            src = os.path.join(preictal_dir, fname)

    if os.path.exists(src):
        shutil.copy(src, os.path.join(dest_dir, fname))
    else:
        missing.append(fname)

print(f"Copied {len(df) - len(missing)} files to {dest_dir}")
if missing:
    print("Missing files", missing)
