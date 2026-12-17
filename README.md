# James Moran | GIS & Environmental Data Portfolio

I use GIS, R, and Python to study environmental change and communicate findings through maps, figures, and research presentations. My graduate work in Forest Resources and Conservation at the University of Florida focuses on geospatial analysis and applied conservation. I am a passionate environmental professional, my main goals in my career are to educate the public and government entities on environmental topics using GIS modeling, data visualizations, and informative graphics.

[CV (PDF)](files/cv/james-moran-cv.pdf) · [LinkedIn](https://www.linkedin.com/in/james-moran-/)

[Live portfolio](https://jamesfmoran3.github.io/james-portfolio-website/) · [Presentations](https://jamesfmoran3.github.io/james-portfolio-website/presentations.html) · [Papers](https://jamesfmoran3.github.io/james-portfolio-website/papers.html) · [Maps](https://jamesfmoran3.github.io/james-portfolio-website/maps.html) · [Outreach Photos and Materials](https://jamesfmoran3.github.io/james-portfolio-website/outreach.html) · [Full Projects](https://jamesfmoran3.github.io/james-portfolio-website/projects/projects.html)

## Repository guide

| Looking for | Start here |
| --- | --- |
| Website pages | [Home](index.qmd) · [Presentations](presentations.qmd) · [Papers](papers.qmd) · [Maps](maps.qmd) · [Outreach Photos and Materials](outreach.qmd) · [Full Projects](projects/projects.qmd) · [Contact](contact.qmd) |
| Project write-ups | [Project index](projects/README.md) · [GIS programming coursework](projects/gis-programming/) |
| R, Python and Jupyter | [Code by project and assignment](code/README.md) |
| Documents | [CV](files/cv/) · [Papers](files/papers/) · [Presentations](files/presentations/) · [Fact sheets](files/fact-sheets/) · [Maps](files/maps/) |
| Maps and figures | [Interactive maps](assets/interactive-maps/) · [Orange Creek](assets/orange-creek/) · [Chicago](assets/chicago/) · [Miami-Dade](assets/miami-dade/) |
| Photos and education materials | [Profile](assets/profile/) · [Outreach](assets/outreach/) · [Forest health](assets/forest-health/) · [Soil health](assets/soil-health/) |
| Website design and publishing | [Styles](styles/) · [Quarto configuration](_quarto.yml) · [Build scripts](scripts/) · [Published site](docs/) |

The five main pages stay at the repository root to keep their web addresses stable. Edit the source folders above. Quarto generates the public copies in `docs/`, including [copies for previously shared links](scripts/preserve-links.ts).

## Selected projects

| Project | What I did | Skills |
| --- | --- | --- |
| [Orange Creek watershed restoration priority](https://jamesfmoran3.github.io/james-portfolio-website/projects/orange-creek-restoration.html) | Identified 181 potential wetland restoration zones using a weighted suitability model and compared them with documented conservation lands. | ArcGIS Pro, Python, raster modeling, spatial overlay |
| [Chicago green infrastructure, urban heat, and flood risk](projects/chicago-gi.md) | Combined census, infrastructure, and environmental data to compare green infrastructure availability with heat and flood susceptibility across Chicago census blocks. | R, spatial joins, raster analysis, regression |
| [Brazilian peppertree monitoring in Florida](projects/brazilian-peppertree.md) | Turned field monitoring records into maps of site visits, thrips detections, and county-level releases. | R, GIS, spatial data cleaning, ecological monitoring |
| [Soil health and sustainable agriculture](projects/soil-health.md) | Supported USDA SARE research through soil and compost sampling, field plot maintenance, and grower outreach. | Field research, sample collection, research communication |
| [Invasive aquatic plants and eutrophication](projects/aquatic-restoration.md) | Compared published case studies and summarized restoration strategies in an academic presentation. | Literature synthesis, aquatic ecology, science communication |

## Featured figure

[![Chicago census-block green infrastructure analysis with maps, regression coefficients, and a scatterplot](assets/chicago/green-infrastructure-analysis.png)](projects/chicago-gi.md)

The Chicago analysis pairs a census-block map with regression and scatterplot outputs to show how green infrastructure relates to environmental and socioeconomic variables. [Read the Chicago case study](projects/chicago-gi.md).

## Technical skills

- **GIS and spatial analysis** — ArcGIS Pro, ArcGIS Online, StoryMaps, `sf`, `terra`, spatial joins, and raster and vector workflows.
- **Programming and statistics** — R, RStudio, tidyverse, ggplot2, JMP, Excel, regression, ANOVA, and experimental design.
- **Environmental research** — Ecological monitoring, invasive species, soil health, field sampling, and conservation outreach.

## Quarto source

This repository also includes the original RStudio and Quarto project. To preview it, open [James Portfolio Website.Rproj](James%20Portfolio%20Website.Rproj) in RStudio or run `quarto preview` from the repository root. Run `quarto render` to rebuild the site in [`docs/`](docs/).
