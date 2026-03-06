source("R/UnsupervisedAnalysis_Functions.R")

US <- readRDS("MyData/rds/US_MyData_preictal.rds")

stat <- TwoGroupAnalysis(US, group = US$meta$ictal, n_bootstraps = 1000, lab = "B.SOiD.labels") #Switch Sex out

# Save outputs
base_name <- tools::file_path_sans_ext(basename("MyData/rds/US_MyData_preictal.rds"))
output_file <- paste0(base_name, "_stats.txt")

sink(output_file)
cat("=== TransitionStats: B.SOiD.labels ===\n\n")
print(stat$Results[[1]]$TransitionStats$B.SOiD.labels)
cat("\n\n=== Statistics ===\n\n")
print(stat$Results[[1]]$Statistics)
sink()

cat("Saved to:", output_file, "\n")