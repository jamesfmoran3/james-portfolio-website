import arcpy
from arcpy.sa import *
from pathlib import Path

work_folder = Path.cwd()

# geodatabase
gdb = next(work_folder.glob("*.gdb"))

# set workspace
arcpy.env.workspace = str(gdb)

# allow overwriting outputs
arcpy.env.overwriteOutput = True

print("Using geodatabase:", gdb)

# reproject termite points to UTM17N
inFC = "Termites_WGS84"
outFC = "Termites_UTM17"

newSR = arcpy.SpatialReference(32617)

arcpy.management.Project(
    inFC,
    outFC,
    newSR
)
#spatial reference
desc = arcpy.Describe(outFC)
sr = desc.spatialReference

print("new projection:", sr.name)
print("CM:", sr.centralMeridian)
print("Unit:", sr.linearUnitName)

#kernel density 
KDERas = KernelDensity(
    outFC,
    None,
    100
)
#save raster
kde_path = str(gdb / "KDE")
KDERas.save(kde_path)

#mean of KDE raster
meanKDE = arcpy.management.GetRasterProperties(
    kde_path,
    "MEAN"
)

print("KDE Mean value:", meanKDE.getOutput(0))

#Clip KDE using Miami boundary
mask = "Miami_boundary"

clippedRas = ExtractByMask(
    kde_path,
    mask
)

#Save clipped KDE
clip_path = str(gdb / "KDE_Clip")
clippedRas.save(clip_path)

#Mean of clipped KDE
meanClip = arcpy.management.GetRasterProperties(
    clip_path,
    "MEAN"
)

print("Clip KDE Mean value:", meanClip.getOutput(0))