# Run from the project folder containing the spatial and tabular inputs.

# ==============================
# LIBRARIES
# ==============================
library(tidyverse)
library(sf)
library(terra)
library(patchwork)
library(viridis)
library(readxl)
library(ggspatial)

sf_use_s2(FALSE)

# ==============================
# 1. LOAD DATA
# ==============================

GR <- read_csv("Green_Roofs_20260412.csv")

Parks <- read_sf("Parks/geo_export_a5804bc6-c737-4b06-b395-fd2a61c4666d.shp")
GIV <- read_sf("Green_Infrastructure_Vision_Data/Green_Infrastructure_Vision_Data.shp")
Campuses <- read_sf("OpenSpaces_Campus_Parks/campus_parks.shp")
chicago_tracts <- read_sf("Census_tracts/geo_export_0b7d3bcf-e5c6-45fd-94eb-f963075c5026.shp")

# Chicago boundary
chicago_boundary <- read_sf("Chicago_Boundary/chicago_boundary.shp")

FloodRisk <- rast("floodsusfinalrast.tif")
MeanTemp  <- rast("finaltemprast.tif")

income_data <- read_excel("medianincomefinal.xls")

# ==============================
# 2. CLEAN GREEN ROOFS
# ==============================

GR_sf <- GR %>%
  mutate(
    LONGITUDE = as.numeric(LONGITUDE),
    LATITUDE  = as.numeric(LATITUDE)
  ) %>%
  st_as_sf(coords = c("LONGITUDE", "LATITUDE"), crs = 4326)

# ==============================
# 3. PROJECTIONS
# ==============================

Parks <- st_transform(Parks, 3435)
GIV <- st_transform(GIV, 3435)
Campuses <- st_transform(Campuses, 3435)
GR_sf <- st_transform(GR_sf, 3435)
chicago_tracts <- st_transform(chicago_tracts, 3435)
chicago_boundary <- st_transform(chicago_boundary, 3435)

# Optional: clip tracts to city boundary
chicago_boundary <- st_make_valid(chicago_boundary)
chicago_tracts <- st_make_valid(chicago_tracts)
chicago_tracts <- st_intersection(chicago_tracts, chicago_boundary)

# ==============================
# 4. ADD MEDIAN INCOME
# ==============================

income_data <- income_data %>%
  mutate(GEOID = as.character(GEOID))

chicago_tracts <- chicago_tracts %>%
  mutate(GEOID = as.character(census_t_1)) %>%
  left_join(income_data, by = "GEOID") %>%
  mutate(median_income = B19049_005M)

# ==============================
# 5. GI DENSITY
# ==============================

gi_combined <- rbind(
  st_make_valid(Parks) %>% select(geometry),
  st_make_valid(GIV) %>% select(geometry),
  st_make_valid(GR_sf) %>% select(geometry),
  st_make_valid(Campuses) %>% select(geometry)
)

gi_vect <- vect(gi_combined)
tracts_vect <- vect(chicago_tracts)

r_template <- rast(ext = ext(tracts_vect), resolution = 100, crs = "EPSG:3435")

gi_raster <- rasterize(gi_vect, r_template, field = 1, background = 0)
gi_density_raster <- focal(gi_raster, w = matrix(1, 5, 5), fun = mean, na.rm = TRUE)
gi_vals <- terra::extract(gi_density_raster, tracts_vect, fun = mean, na.rm = TRUE)

chicago_tracts$gi_density <- gi_vals[, 2]

# ==============================
# 6. RASTER EXTRACTION
# ==============================

MeanTemp  <- project(MeanTemp, crs(tracts_vect))
FloodRisk <- project(FloodRisk, crs(tracts_vect))

chicago_tracts$temp  <- terra::extract(MeanTemp, tracts_vect, fun = mean)[, 2]
chicago_tracts$flood <- terra::extract(FloodRisk, tracts_vect, fun = mean)[, 2]

# ==============================
# 7. HOTSPOT CLASSIFICATION
# ==============================

chicago_tracts <- chicago_tracts %>%
  mutate(
    temp_rank  = ntile(temp, 5),
    flood_rank = ntile(flood, 5),
    gi_rank    = ntile(gi_density, 5),
    hotspot_type = case_when(
      temp_rank >= 4 & flood_rank >= 4 & gi_rank <= 2 ~ "High Risk / Low GI",
      temp_rank <= 2 & flood_rank <= 2 & gi_rank >= 4 ~ "Low Risk / High GI",
      TRUE ~ "Moderate"
    )
  )

# ==============================
# 8. FILTER TO HOTSPOTS ONLY
# for regression only
# ==============================

hotspots_only <- chicago_tracts %>%
  filter(hotspot_type == "High Risk / Low GI") %>%
  drop_na(temp, flood, median_income, gi_density)

# ==============================
# 9. COLOR PALETTE
# ==============================

hotspot_colors <- c(
  "High Risk / Low GI" = "#D55E00",
  "Low Risk / High GI" = "#0072B2",
  "Moderate" = "#D9D9D9"
)

accent_blue  <- "#4EA3F1"
neutral_grey <- "#6E6E6E"
grid_grey    <- "#D9D9D9"

# ==============================
# 10. SHARED THEME
# ==============================

theme_pub <- theme_minimal(base_size = 12) +
  theme(
    plot.title = element_text(face = "bold", size = 12),
    legend.title = element_text(face = "bold"),
    panel.grid.minor = element_blank(),
    panel.grid.major = element_line(color = grid_grey, linewidth = 0.5)
  )

# ==============================
# 11. DOWNTOWN HIGHLIGHT
# moved slightly higher
# ==============================

downtown_pt <- st_sfc(st_point(c(-87.6298, 41.8850)), crs = 4326) %>%
  st_transform(3435)

downtown_xy <- st_coordinates(downtown_pt)

theta <- seq(0, 2 * pi, length.out = 300)
circle_radius <- 6000

downtown_circle <- tibble(
  x = downtown_xy[1] + circle_radius * cos(theta),
  y = downtown_xy[2] + circle_radius * sin(theta)
)

downtown_label <- tibble(
  x = downtown_xy[1] + 2500,
  y = downtown_xy[2] + 7500,
  label = "Downtown"
)

# ==============================
# 12. MAIN MAP
# ==============================

map_plot <- ggplot(chicago_tracts) +
  geom_sf(aes(fill = hotspot_type), color = "white", linewidth = 0.08) +
  geom_sf(data = chicago_boundary, fill = NA, color = "black", linewidth = 0.6) +
  geom_path(
    data = downtown_circle,
    aes(x = x, y = y),
    inherit.aes = FALSE,
    color = "black",
    linewidth = 0.8
  ) +
  geom_text(
    data = downtown_label,
    aes(x = x, y = y, label = label),
    inherit.aes = FALSE,
    size = 4,
    fontface = "bold",
    color = "black"
  ) +
  scale_fill_manual(values = hotspot_colors) +
  annotation_scale(
    location = "bl",
    width_hint = 0.20,
    text_cex = 0.8,
    unit_category = "imperial"
  ) +
  annotation_north_arrow(
    location = "tl",
    style = north_arrow_fancy_orienteering,
    height = unit(0.7, "cm"),
    width = unit(0.7, "cm")
  ) +
  coord_sf(datum = NA, clip = "off") +
  labs(
    title = "(a) Chicago UHI Susceptible Census Blocks",
    fill = "Classification",
    x = NULL,
    y = NULL
  ) +
  theme_pub +
  theme(
    axis.text = element_blank(),
    axis.ticks = element_blank(),
    axis.title = element_blank(),
    panel.grid = element_blank(),
    legend.position = c(0.75, 0.91),
    legend.justification = c(0, 1),
    legend.background = element_rect(fill = scales::alpha("white", 0.9), color = NA),
    legend.key.height = unit(0.45, "cm"),
    legend.key.width = unit(0.45, "cm"),
    legend.text = element_text(size = 9),
    legend.title = element_text(size = 10, face = "bold"),
    plot.margin = margin(5.5, 10, 5.5, 5.5)
  )

# ==============================
# 13. REGRESSION (HOTSPOTS ONLY)
# ==============================

reg_model <- lm(gi_density ~ temp + flood + median_income, data = hotspots_only)

reg_df <- as.data.frame(coef(summary(reg_model)))
reg_df$variable <- rownames(reg_df)

var_labels <- c(
  "temp" = "Mean Temperature",
  "flood" = "Flood Susceptibility",
  "median_income" = "Median Income"
)

reg_plot_df <- reg_df %>%
  filter(variable != "(Intercept)") %>%
  mutate(
    lower = Estimate - 1.96 * `Std. Error`,
    upper = Estimate + 1.96 * `Std. Error`,
    variable_label = recode(variable, !!!var_labels)
  )

# ==============================
# 14. COEFFICIENT PLOT
# ==============================

lollipop_plot <- ggplot(
  reg_plot_df,
  aes(y = reorder(variable_label, Estimate), x = Estimate)
) +
  geom_vline(
    xintercept = 0,
    linetype = "dashed",
    color = neutral_grey,
    linewidth = 0.8
  ) +
  geom_errorbarh(
    aes(xmin = lower, xmax = upper),
    height = 0,
    linewidth = 1.2,
    color = accent_blue
  ) +
  geom_point(
    size = 3.2,
    shape = 21,
    stroke = 1.3,
    fill = "white",
    color = accent_blue
  ) +
  labs(
    title = "(b) Regression Analysis",
    x = "Effect on GI Density",
    y = NULL
  ) +
  theme_pub +
  theme(
    legend.position = "none",
    panel.grid.major.y = element_blank(),
    axis.line.x = element_blank(),
    axis.ticks.x = element_blank(),
    plot.margin = margin(5.5, 5.5, 2, 5.5)
  )

# ==============================
# 15. STRONGEST RELATIONSHIP
# ==============================

best_var <- reg_plot_df %>%
  arrange(desc(abs(Estimate))) %>%
  slice(1) %>%
  pull(variable)

best_var_label <- recode(best_var, !!!var_labels)

scatter_plot <- ggplot(
  chicago_tracts,
  aes_string(x = best_var, y = "gi_density")
) +
  geom_point(alpha = 0.5, color = accent_blue, size = 2) +
  geom_smooth(method = "lm", color = "black", linewidth = 0.9, se = TRUE, fill = "grey75") +
  scale_y_continuous(labels = scales::label_percent(accuracy = 1)) +
  labs(
    title = paste0("(c) GI Density vs ", best_var_label),
    x = ifelse(best_var == "flood", "Flood Susceptibility", best_var_label),
    y = "GI Density (%)"
  ) +
  theme_pub +
  theme(
    axis.title.y = element_text(margin = margin(r = 1)),
    legend.position = "none",
    plot.margin = margin(2, 5.5, 5.5, 5.5)
  )

# ==============================
# 16. FINAL LAYOUT
# ==============================

right_panel <- lollipop_plot / scatter_plot +
  plot_layout(heights = c(0.95, 1.05))

final_fig <- map_plot | right_panel +
  plot_layout(widths = c(2.1, 0.62))

# ==============================
# 17. EXPORT
# ==============================

ggsave(
  "GI_final_figure_large_map.png",
  final_fig,
  width = 13.5,
  height = 8,
  dpi = 300,
  bg = "white"
)