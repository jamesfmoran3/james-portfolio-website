library(ggplot2)
library(dplyr)
library(ggimage)

### IMAGES
img_sun   <- "sun.png"
img_car   <- "car.png"
img_cloud <- "cloud.png"

### COLORS
bg_col <- "#344E6B"

day_col   <- "#F4D35E"
night_col <- "#A7C7FF"

zone_panel_cols <- c(
  "RURAL" = "#6BAA37",
  "DOWNTOWN" = "#7A2730",
  "GREEN_INFRASTRUCTURE" = "#3B98B8",
  "PARK" = "#4FAE65",
  "SUBURBAN" = "#B7A34A")

zone_bar_cols <- c(
  "RURAL" = "#6BAA37",
  "DOWNTOWN" = "#8E2315",
  "GREEN_INFRASTRUCTURE" = "#42B7B2",
  "PARK" = "#53B36A",
  "SUBURBAN" = "#D9B32C")

arrow_orange <- "#F28E2B"
arrow_blue   <- "#3B82F6"


### LAND-USE ZONES
zones <- tibble(zone = c("RURAL", "DOWNTOWN", "GREEN_INFRASTRUCTURE", "PARK", "SUBURBAN"),
                xmin = c(1.0, 2.9, 5.9, 8.0, 9.0),
                xmax = c(2.9, 5.9, 8.0, 9.0, 11.2),
                xmid = (xmin + xmax) / 2,
                label = c("RURAL", "URBAN", "GREEN\nINFRASTRUCTURE", "PARK", "SUBURBAN"))

### TEMPERATURE CURVES

day_pts <- tibble(
  x = c(1.0, 1.6, 2.4, 3.0, 3.8, 4.7, 5.8, 6.6, 7.3, 8.0, 8.5, 9.0, 10.0, 11.2),
  y = c(30.0, 30.1, 30.6, 31.4, 32.8, 33.6, 33.5, 33.1, 32.6, 31.8, 31.2, 31.0, 31.8, 32.1))

night_pts <- tibble(
  x = c(1.0, 1.6, 2.4, 3.0, 3.8, 4.7, 5.8, 6.6, 7.3, 8.0, 8.5, 9.0, 10.0, 11.2),
  y = c(28.0, 28.1, 28.5, 29.0, 29.5, 29.8, 29.7, 29.4, 29.1, 28.7, 28.5, 28.4, 28.9, 29.1))

day_curve <- as.data.frame(spline(day_pts$x, day_pts$y, n = 500))
night_curve <- as.data.frame(spline(night_pts$x, night_pts$y, n = 500))

day_curve$y <- day_curve$y + 0.10 * sin(day_curve$x * 6) + 0.05 * sin(day_curve$x * 13)
night_curve$y <- night_curve$y + 0.06 * sin(night_curve$x * 6) + 0.03 * sin(night_curve$x * 11)

### SHAPES

rural_trees <- tibble(
  x = c(1.35, 2.25),
  y = 26.0)

downtown_rects <- tibble(
  xmin = c(3.15, 3.45, 3.80, 4.15, 4.55, 4.95, 5.35),
  xmax = c(3.40, 3.75, 4.10, 4.45, 4.85, 5.25, 5.65),
  ymin = 25.55,
  ymax = c(27.35, 26.90, 27.10, 26.80, 27.30, 27.05, 26.75))

car_df <- tibble(
  x = 4.45,
  y = 26.0,
  image = img_car)

green_rects <- tibble(
  xmin = c(6.20, 6.65, 7.10),
  xmax = c(6.50, 6.95, 7.40),
  ymin = 25.55,
  ymax = c(27.10, 27.00, 26.90))

green_roof_trees <- tibble(
  x = c((6.20 + 6.50) / 2, (6.65 + 6.95) / 2, (7.10 + 7.40) / 2),
  y = c(27.10, 27.00, 26.90) + 0.06)

park_trees <- tibble(
  x = c(8.25, 8.50, 8.75),
  y = 26.0)

suburb_houses <- tibble(
  x = c(9.50, 10.10, 10.60),
  y = 25.7)

### ARROWS AND WEATHER

sun_df <- tibble(
  x = 1.15,
  y = 33.95,
  image = img_sun)

#clouds
cloud_downtown <- tibble(
  x = 5.45,
  y = 32.45,
  image = img_cloud)


cloud_park <- tibble(
  x = 8.58,
  y = 31.95,
  image = img_cloud)

#sun to first building
arrow1 <- tibble(
  x = 1.20, y = 33.80,
  xend = 4.20, yend = 27.05)
arrow1_label <- tibble(
  x = 2.22, y = 31.90, label = "1")

#car arrow
arrow2 <- tibble(
  x = 4.45, y = 26.55,
  xend = 4.45, yend = 28.10)
arrow2_label <- tibble(
  x = 4.72, y = 27.98, label = "2")

#sun to GI building
arrow3_diag <- tibble(
  x = 1.20, y = 33.80,
  xend = 6.80, yend = 27.20)
arrow3_vert <- tibble(
  x = 6.80, y = 27.20,
  xend = 6.80, yend = 28.90)

#arrow label pos
arrow3_label <- tibble(
  x = 7.1, y = 27.7, label = "3")

#cloud 2
arrow4 <- tibble(
  x = 5.45, y = 31.95,
  xend = 5.45, yend = 27.35)
arrow4_label <- tibble(
  x = 5.60, y = 30.1, label = "4")


# Cloud arrow
arrow5 <- tibble(
  x = 8.58, y = 31.00,
  xend = 8.58, yend = 27.05)
arrow5_label <- tibble(
  x = 8.72, y = 29.30, label = "5")

# park arrow
arrow6 <- tibble(
  x = 8.48, y = 26.95,
  xend = 8.48, yend = 28.85)
arrow6_label <- tibble(
  x = 8.30, y = 28, label = "6")

# PLOT - opted for ggplot the diagrammer wasnt working well for this
p <- ggplot() +
  theme_void() +
  theme(
    plot.background = element_rect(fill = bg_col, color = NA),
    panel.background = element_rect(fill = bg_col, color = NA),
    plot.margin = margin(24, 24, 24, 40)) +
  
  geom_rect(
    data = zones,
    aes(xmin = xmin, xmax = xmax, ymin = 24.8, ymax = 33.8, fill = zone),
    alpha = 0.14,
    color = NA) +
  geom_rect(
    data = zones,
    aes(xmin = xmin, xmax = xmax, ymin = 24.8, ymax = 29.3, fill = zone),
    alpha = 0.10,
    color = NA) +
  
  geom_line(
    data = day_curve,
    aes(x = x, y = y),
    color = day_col,
    linewidth = 2.8,
    lineend = "round") +
  geom_line(
    data = night_curve,
    aes(x = x, y = y),
    color = night_col,
    linewidth = 2.8,
    lineend = "round") +
  
  annotate("text", x = 1.15, y = 30.65, label = "DAY",
           color = day_col, hjust = 0, size = 18/3, fontface = "bold") +
  annotate("text", x = 1.15, y = 28.65, label = "NIGHT",
           color = night_col, hjust = 0, size = 18/3, fontface = "bold") +
  annotate("text", x = 0.62, y = 31.0, label = "Temperature (°C)",
           color = "white", angle = 90, size = 16/3) +
  
  geom_rect(
    data = zones,
    aes(xmin = xmin, xmax = xmax, ymin = 24.8, ymax = 25.55, fill = zone),
    color = NA,
    alpha = 1) +
  
  geom_text(
    data = zones,
    aes(x = xmid, y = 25.16, label = label),
    color = "white",
    size = 15/3,
    fontface = "bold",
    lineheight = 0.9) +
  
  # rural
  geom_point(data = rural_trees, aes(x = x, y = y + 0.22), size = 10, color = "#46C97A", alpha = 0.95) +
  geom_point(data = rural_trees, aes(x = x - 0.06, y = y + 0.12), size = 7, color = "#46C97A", alpha = 0.95) +
  geom_point(data = rural_trees, aes(x = x + 0.06, y = y + 0.12), size = 7, color = "#46C97A", alpha = 0.95) +
  geom_segment(data = rural_trees, aes(x = x, xend = x, y = y - 0.25, yend = y + 0.03),
               color = "#C99A6B", linewidth = 2.2) +
  
  # urban
  geom_rect(
    data = downtown_rects,
    aes(xmin = xmin, xmax = xmax, ymin = ymin, ymax = ymax),
    fill = "#B30000",
    color = NA) +
  geom_segment(
    data = downtown_rects,
    aes(x = xmin + 0.05, xend = xmin + 0.05, y = ymin + 0.15, yend = ymax - 0.1),
    color = "#D94B3D",
    linewidth = 0.8) +
  
  ggimage::geom_image(
    data = car_df,
    aes(x = x, y = y, image = image),
    size = 0.08,
    asp = 1) +
  
  # green infrastructure
  geom_rect(
    data = green_rects,
    aes(xmin = xmin, xmax = xmax, ymin = ymin, ymax = ymax),
    fill = "#6F7F8A",
    color = NA) +
  geom_point(data = green_roof_trees, aes(x = x, y = y + 0.14), size = 7, color = "#46C97A", alpha = 0.95) +
  geom_point(data = green_roof_trees, aes(x = x - 0.04, y = y + 0.08), size = 4.5, color = "#46C97A", alpha = 0.95) +
  geom_point(data = green_roof_trees, aes(x = x + 0.04, y = y + 0.08), size = 4.5, color = "#46C97A", alpha = 0.95) +
  geom_segment(data = green_roof_trees, aes(x = x, xend = x, y = y - 0.03, yend = y + 0.05),
               color = "#C99A6B", linewidth = 1.4) +
  
  # parky
  geom_point(data = park_trees, aes(x = x, y = y + 0.22), size = 10, color = "#46C97A", alpha = 0.95) +
  geom_point(data = park_trees, aes(x = x - 0.06, y = y + 0.12), size = 7, color = "#46C97A", alpha = 0.95) +
  geom_point(data = park_trees, aes(x = x + 0.06, y = y + 0.12), size = 7, color = "#46C97A", alpha = 0.95) +
  geom_segment(data = park_trees, aes(x = x, xend = x, y = y - 0.25, yend = y + 0.03),
               color = "#C99A6B", linewidth = 2.0) +
  
  # suburbs
  geom_polygon(
    data = bind_rows(lapply(seq_len(nrow(suburb_houses)), function(i) {
      x0 <- suburb_houses$x[i]
      y0 <- suburb_houses$y[i]
      tibble(
        grp = i,
        x = c(x0 - 0.14, x0, x0 + 0.14, x0 + 0.14, x0 - 0.14),
        y = c(y0 + 0.18, y0 + 0.42, y0 + 0.18, y0 - 0.05, y0 - 0.05))})),
    aes(x = x, y = y, group = grp),
    fill = "#F2D67D",
    color = NA) +
  
  # Sun + clouds
  ggimage::geom_image(data = sun_df, aes(x = x, y = y, image = image), size = 0.07, asp = 1) +
  ggimage::geom_image(data = cloud_downtown, aes(x = x, y = y, image = image), size = 0.07, asp = 1) +
  ggimage::geom_image(data = cloud_park, aes(x = x, y = y, image = image), size = 0.07, asp = 1) +
  
  # Arrows
  geom_segment(data = arrow1, aes(x = x, y = y, xend = xend, yend = yend),
               color = arrow_orange, linewidth = 1.0,
               arrow = arrow(length = grid::unit(0.16, "inches"), type = "closed")) +
  geom_text(data = arrow1_label, aes(x = x, y = y, label = label),
            color = "white", size = 7, fontface = "bold") +
  
  geom_segment(data = arrow2, aes(x = x, y = y, xend = xend, yend = yend),
               color = arrow_orange, linewidth = 1.0,
               arrow = arrow(length = grid::unit(0.16, "inches"), type = "closed")) +
  geom_text(data = arrow2_label, aes(x = x, y = y, label = label),
            color = "white", size = 7, fontface = "bold") +
  
  geom_segment(data = arrow3_diag, aes(x = x, y = y, xend = xend, yend = yend),
               color = arrow_orange, linewidth = 1.0) +
  geom_segment(data = arrow3_vert, aes(x = x, y = y, xend = xend, yend = yend),
               color = arrow_orange, linewidth = 1.0,
               arrow = arrow(length = grid::unit(0.16, "inches"), type = "closed")) +
  geom_text(data = arrow3_label, aes(x = x, y = y, label = label),
            color = "white", size = 7, fontface = "bold") +
  
  geom_segment(data = arrow4, aes(x = x, y = y, xend = xend, yend = yend),
               color = arrow_blue, linewidth = 1.1,
               arrow = arrow(length = grid::unit(0.16, "inches"), type = "closed")) +
  geom_text(data = arrow4_label, aes(x = x, y = y, label = label),
            color = "white", size = 7, fontface = "bold") +
  
  geom_segment(data = arrow5, aes(x = x, y = y, xend = xend, yend = yend),
               color = arrow_blue, linewidth = 1.1,
               arrow = arrow(length = grid::unit(0.16, "inches"), type = "closed")) +
  geom_text(data = arrow5_label, aes(x = x, y = y, label = label),
            color = "white", size = 7, fontface = "bold") +

  
  geom_segment(data = arrow6, aes(x = x, y = y, xend = xend, yend = yend),
               color = arrow_blue, linewidth = 1.2,
               arrow = arrow(length = grid::unit(0.16, "inches"), type = "closed")) +
  geom_text(data = arrow6_label, aes(x = x, y = y, label = label),
            color = "white", size = 7, fontface = "bold") +
  
  # Title
  annotate("text", x = 1.0, y = 35.2, label = "URBAN HEAT ISLAND EFFECT",
           color = "white", hjust = 0, size = 32/3, fontface = "bold") +
  annotate("text", x = 1.0, y = 34.45, label = "Temperature increases in urban centers",
           color = "white", hjust = 0, size = 14/3) +
  
  # Footer
  annotate("text", x = 1.0, y = 24.05, label = "Source: NASA UHI Data 2022",
           color = "white", hjust = 0, size = 7/3, alpha = 0.9) +
  annotate("text", x = 11.2, y = 24.05, label = "Created by James Moran 2026",
           color = "white", hjust = 1, size = 10/3, fontface = "bold", alpha = 0.95) +
  
  scale_fill_manual(values = zone_bar_cols, guide = "none") +
  coord_cartesian(xlim = c(0.5, 11.4), ylim = c(23.8, 35.6), expand = FALSE)

#save
ggsave(
  "FIGURE1.png",
  p,
  width = 14,
  height = 7.875,
  dpi = 300,
  bg = bg_col)