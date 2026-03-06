source("R/UnsupervisedAnalysis_Functions.R")
library(ggplot2)

# ---- CHANGE THESE ----
input_file <- "MyData/rds/US_MyData_preictal.rds"
output_file <- "umap_plot_preictal_raw.png"
colorby <- "ictal"
group_labels <- c("0" = "Preictal", "1" = "Ictal")
group_colors <- c("Non-Preictal" = "#E69F00", "Ictal" = "#56B4E9")
# -----------------------

gc()
US <- readRDS(input_file)

# Add metadata to US object
metadata <- read.csv("MyData/ictal_preictal_metadata.csv")
rownames(metadata) <- metadata$processed_filename
metadata$processed_filename <- NULL
US <- AddMetaData(US, metadata)

# Generate the UMAP embedding via Plot2DEmbedding
p <- Plot2DEmbedding(US, transitionmatrices = "B.SOiD.labels", method = "umap", colorby = colorby)

# Extract the UMAP coordinates from the ggplot object
df <- p$data

# Convert to discrete factor with user-specified labels
original_levels <- sort(unique(na.omit(df$col)))
df$col <- factor(df$col, levels = original_levels, labels = group_labels[as.character(original_levels)])

# Remove NAs for stats
df_clean <- df[!is.na(df$col), ]

# Calculate group centers (mean X1, X2)
centers <- aggregate(cbind(X1, X2) ~ col, data = df_clean, FUN = mean)

# Calculate difference between group means
mean_diff_x1 <- centers$X1[2] - centers$X1[1]
mean_diff_x2 <- centers$X2[2] - centers$X2[1]
eucl_dist <- sqrt(mean_diff_x1^2 + mean_diff_x2^2)

# Annotation label
diff_label <- sprintf("Delta Mean = %.3f", eucl_dist)

# Build the plot
p2 <- ggplot(df, aes(X1, X2, color = col)) +
  geom_point(size = (1 + df$sz), alpha = (0.5 + 0.5 * df$sz)) +
  # Group centroids as crosses (hidden from legend)
  geom_point(data = centers, aes(X1, X2, color = col),
             size = 5, shape = 3, stroke = 2, show.legend = FALSE) +
  # Annotate with difference of means
  annotate("text",
           x = mean(centers$X1),
           y = min(df_clean$X2) - 0.3,
           label = diff_label, size = 4, fontface = "bold") +
  scale_color_manual(name = colorby, values = group_colors) +
  theme_bw() +
  theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank()) +
  labs(x = "UMAP 1", y = "UMAP 2")

print(p2)
ggsave(output_file, p2, width = 8, height = 6)
