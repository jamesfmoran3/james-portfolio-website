import arcpy
from pathlib import Path

# Assignment 5: Spatial Data Management
# GIS 6103 - Fall 2026
# ------------------------------------------------------------

# Allow outputs to be overwritten while testing/rerunning.
arcpy.env.overwriteOutput = True


# 1. Set up relative paths


# The assignment expects the script to be run from the directory
# that contains both this .py file and the Wilson_NC folder.
scriptDir = Path.cwd()
WilsonDir = scriptDir / "Wilson_NC"
WilsonGDB = WilsonDir / "Wilson_NC.gdb"

if not WilsonDir.exists():
    raise FileNotFoundError(
        f"Could not find the Wilson_NC folder in the current working directory:\n{scriptDir}"
    )

if not WilsonGDB.exists():
    raise FileNotFoundError(
        f"Could not find Wilson_NC.gdb here:\n{WilsonGDB}"
    )


# 2. Create Powerlines polyline feature class
#    using County's spatial reference programmatically


county = WilsonGDB / "County"
powerlines = WilsonGDB / "Powerlines"

# arcpy.da.Describe() returns dataset properties in dictionary form.
county_desc = arcpy.da.Describe(str(county))
county_sr = county_desc["spatialReference"]

# Delete Powerlines if it already exists so the script can be rerun.
if arcpy.Exists(str(powerlines)):
    arcpy.management.Delete(str(powerlines))

arcpy.management.CreateFeatureclass(
    out_path=str(WilsonGDB),
    out_name="Powerlines",
    geometry_type="POLYLINE",
    spatial_reference=county_sr
)


# 3. Traverse Wilson_NC with arcpy.da.Walk()
#    and count requested dataset types

point_count = 0
polyline_count = 0
polygon_count = 0
raster_count = 0
table_count = 0
shapefile_count = 0

walk = arcpy.da.Walk(
    str(WilsonDir),
    topdown=True,
    datatype=["FeatureClass", "Table", "RasterDataset"]
)

for dirpath, dirnames, filenames in walk:
    for filename in filenames:

        full_path = Path(dirpath) / filename
        desc = arcpy.Describe(str(full_path))

        # Count feature classes by geometry.
        # This includes both geodatabase feature classes and shapefiles.
        if desc.dataType in ["FeatureClass", "ShapeFile"]:
            if desc.shapeType == "Point":
                point_count += 1
            elif desc.shapeType == "Polyline":
                polyline_count += 1
            elif desc.shapeType == "Polygon":
                polygon_count += 1

        # Count shapefiles separately.
        if full_path.suffix.lower() == ".shp":
            shapefile_count += 1

        # Count raster datasets.
        if desc.dataType == "RasterDataset":
            raster_count += 1

        # Count standalone tables, but do not count a .dbf that belongs
        # to a shapefile with the same base name.
        if desc.dataType == "Table":
            if full_path.suffix.lower() == ".dbf":
                matching_shp = full_path.with_suffix(".shp")
                if matching_shp.exists():
                    continue

            table_count += 1

# Print requested totals.
print("Content of Wilson_NC folder:")
print(f"Point feature classes: {point_count}")
print(f"Polyline feature classes: {polyline_count}")
print(f"Polygon feature classes: {polygon_count}")
print(f"Raster datasets: {raster_count}")
print(f"Tables: {table_count}")
print(f"Shapefiles: {shapefile_count}")

# 4. List standalone polyline feature classes in Wilson_NC.gdb
#    and print each spatial reference

# Setting the workspace to the ROOT of the geodatabase means
# ListFeatureClasses() will list the standalone feature classes 
# Feature classes inside the Water feature dataset excluded.
arcpy.env.workspace = str(WilsonGDB)

line_feature_classes = arcpy.ListFeatureClasses(feature_type="Polyline")

print()
print("Standalone polyline feature classes in gdb:")

for feature_class in line_feature_classes:
    fc_desc = arcpy.Describe(feature_class)
    print(f"{feature_class}: {fc_desc.spatialReference.name}")
