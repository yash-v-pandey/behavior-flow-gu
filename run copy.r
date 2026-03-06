source("R/UnsupervisedAnalysis_Functions.R")

US <- readRDS("MyData/US_smoothed_prerictal.rds")
US <- CalculateMetrics(US)
US <- AddTransitionMatrixData(US)
saveRDS(US, "MyData/rds/US_MyData_preictal.rds")