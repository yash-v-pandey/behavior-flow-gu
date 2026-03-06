# Load functions
source("R/UnsupervisedAnalysis_Functions.R")

# Load your clustered data
US <- LoadFromCSVs("MyData/processed_labels_pose_preictal", sep = ",")

# Load and attach metadata
meta <- read.table("MyData/ictal_preictal_metadata.csv", sep = ",", header = TRUE)
rownames(meta) <- meta$processed_filename  # replace 'filename' with your actual column name
US <- AddMetaData(US, meta)

# Smooth labels +- 5 avg
US <- SmoothLabels_US(US, integration_period = 5)
saveRDS(US, "MyData/US_smoothed_prerictal.rds")
# Calculate metrics
US <- CalculateMetrics(US)

# Calculate transition matrices
US <- AddTransitionMatrixData(US)

# Save processed object
saveRDS(US, "MyData/rds/US_MyData_preictal.rds")