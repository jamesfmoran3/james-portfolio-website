install.packages("DiagrammeR")
library(DiagrammeR)
library(tidyverse)
library(biscale)     
library(cowplot)
library(ggplot2)

library(DiagrammeR)

grViz("
digraph workflow {

  graph [
  layout = dot,
  rankdir = TB,
  bgcolor = white,
  splines = ortho,
  nodesep = 0.28,
  ranksep = 0.42,
  pad = 0.15,
  label = 'Workflow for evaluating the effect of UHI and income\n on green infrastructure planning in Chicago, IL',
  labelloc = t,
  labeljust = c,
  fontsize = 20,
  fontname = 'Helvetica-Bold'
]

  node [
    shape = rectangle,
    style = 'rounded,filled',
    fontname = 'Helvetica',
    fontsize = 10,
    color = '#4A4A4A',
    penwidth = 1.0,
    width = 2.15,
    height = 0.58
  ]

  edge [
    color = '#333333',
    penwidth = 1.0,
    arrowsize = 0.55
  ]

  # =========================
  # DATA ACQUISITION
  # =========================
  subgraph cluster_data {
    label = 'DATA ACQUISITION'
    labelloc = t
    labeljust = c
    style = 'rounded,filled'
    fillcolor = '#E3F2FD'
    color = '#5B9BD5'
    fontcolor = '#0277BD'
    fontsize = 14
    fontname = 'Helvetica-Bold'
    penwidth = 1.1

    node [
      shape = folder,
      style = 'filled',
      fillcolor = '#FFF6BF',
      color = '#7A7A7A',
      fontcolor = 'black',
      width = 2.35,
      height = 0.72
    ]

    census_files [label = 'Census Data\nTracts + Income\n(US Census)']
    boundary     [label = 'Chicago Boundary SHP\n(Chicago Data Portal)']
    gi_files     [label = 'GI SHP\nGreen Roofs, Parks,\nGI Vision, Campuses\n(CMAP)']
    env_files    [label = 'Environmental Rasters\nTemperature + Flood\n(CMAP and NASA)']

    {rank = same; census_files; boundary}
    {rank = same; gi_files; env_files}
  }

  # =========================
  # DATA PREPARATION
  # =========================
  subgraph cluster_prep {
    label = 'DATA PREPARATION'
    labelloc = t
    labeljust = c
    style = 'rounded,filled'
    fillcolor = '#F3E5F5'
    color = '#B37AD9'
    fontcolor = '#7B1FA2'
    fontsize = 14
    fontname = 'Helvetica-Bold'
    penwidth = 1.1

    node [
      shape = rectangle,
      style = 'rounded,filled',
      fillcolor = '#F7F0FF',
      color = '#7A7A7A',
      width = 2.35,
      height = 0.62
    ]

    project_all [label = 'Project Layers to EPSG:3435\n(st_transform)']
    prep_census [label = 'Join Income + Clip\nCensus Blocks to Chicago Boundary\n(left_join + st_intersection)']

    {rank = same; project_all; prep_census}
  }

  # =========================
  # GEOSPATIAL ANALYSIS
  # =========================
  subgraph cluster_analysis {
    label = 'GEOSPATIAL ANALYSIS'
    labelloc = t
    labeljust = c
    style = 'rounded,filled'
    fillcolor = '#FBEBD8'
    color = '#F0A35E'
    fontcolor = '#EF6C00'
    fontsize = 14
    fontname = 'Helvetica-Bold'
    penwidth = 1.1

    node [
      shape = rectangle,
      style = 'rounded,filled',
      fillcolor = '#FFF8EF',
      color = '#7A7A7A',
      width = 2.35,
      height = 0.62
    ]

    gi_density  [label = 'Merge + Rasterize GI\nand Compute GI Density\n(rast + terra::extract)']
    env_extract [label = 'Extract Mean Temperature\nand Flood Susceptibility\n(terra::extract)']
    hotspot     [label = 'Hotspot Classification']
    regression  [label = 'Hotspot Regression\nAnalysis']
    predictor   [label = 'Identify Strongest\nPredictor']

    {rank = same; gi_density; env_extract}
  }

  # =========================
  # FINAL FIGURES
  # =========================
  subgraph cluster_figures {
    label = 'FINAL FIGURES'
    labelloc = t
    labeljust = c
    style = 'rounded,filled'
    fillcolor = '#E7ECFF'
    color = '#7C92F5'
    fontcolor = '#4361EE'
    fontsize = 14
    fontname = 'Helvetica-Bold'
    penwidth = 1.1

    node [
      shape = rectangle,
      style = 'rounded,filled',
      fillcolor = '#F2F5FF',
      color = '#7A7A7A',
      width = 2.2,
      height = 0.66
    ]

    fig1 [label = 'Figure 3a\nChicago UHI Susceptible\nCensus Blocks Map']
    fig2 [label = 'Figure 3b\nRegression Analysis']
    fig3 [label = 'Figure 3c\nGI Density vs\nFlood Susceptibility']

    {rank = same; fig1; fig2; fig3}
  }

  # =========================
  # PACKAGES USED
  # centered at bottom
  # =========================
  subgraph cluster_packages {
    label = 'PACKAGES USED'
    labelloc = t
    labeljust = c
    style = 'rounded,filled'
    fillcolor = '#EFEFEF'
    color = '#9A9A9A'
    fontcolor = '#555555'
    fontsize = 12
    fontname = 'Helvetica-Bold'
    penwidth = 1.0

    node [
      shape = rectangle,
      style = 'filled',
      fillcolor = '#F8F8F8',
      color = '#8A8A8A',
      width = 1.18,
      height = 0.40,
      fontname = 'Helvetica',
      fontsize = 9
    ]

    readxl
    ggspatial
    patchwork
    ggplot2
    terra
    sf
    tidyverse

    {rank = same; readxl; ggspatial; patchwork; ggplot2; terra; sf; tidyverse}
  }

  # =========================
  # WORKFLOW
  # =========================

  census_files -> project_all
  boundary     -> project_all
  gi_files     -> project_all
  env_files    -> project_all

  project_all  -> prep_census
  census_files -> prep_census
  boundary     -> prep_census

  prep_census  -> gi_density
  gi_files     -> gi_density

  prep_census  -> env_extract
  env_files    -> env_extract

  gi_density   -> hotspot
  env_extract  -> hotspot

  hotspot      -> regression
  regression   -> predictor

  hotspot      -> fig1
  regression   -> fig2
  predictor    -> fig3

  # invisible anchors to keep centered bottom packages
  fig2 -> ggplot2 [style = invis, weight = 1]
}
")