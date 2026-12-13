import arcpy
from pathlib import Path


#paths

arcpy.env.overwriteOutput = True

scriptDir = Path.cwd()
dbDir = scriptDir / "Landpolygons.gdb"

gps = dbDir / "GPS"
outputFC = dbDir / "Blockpolygons"


#delete existing outputs

if arcpy.Exists(str(outputFC)):
    arcpy.management.Delete(str(outputFC))


#GPS spatial reference

desc = arcpy.Describe(str(gps))
spatialRef = desc.spatialReference


#create polygons

arcpy.management.CreateFeatureclass(
    str(dbDir),
    "Blockpolygons",
    "POLYGON",
    spatial_reference=spatialRef
)


#add BlockID

arcpy.management.AddField(
    str(outputFC),
    "BlockID",
    "TEXT"
)


#Group points by BlockID

blocks = {}

fields = ("SHAPE@", "Block")

with arcpy.da.SearchCursor(
    str(gps),
    fields
) as cursor:

    for row in cursor:

        pointGeometry = row[0]
        blockID = row[1]

        point = pointGeometry.firstPoint

        if blockID not in blocks:
            blocks[blockID] = arcpy.Array()

        blocks[blockID].add(point)


#insert polygons into output feature class

fields = ("SHAPE@", "BlockID")

with arcpy.da.InsertCursor(
    str(outputFC),
    fields
) as cursor:

    for blockID, pointArray in blocks.items():

        polygon = arcpy.Polygon(
            pointArray,
            spatialRef
        )

        cursor.insertRow(
            (polygon, blockID)
        )

        area = round(polygon.area)

        print(
            f"Area for polygon {blockID} is {area} sqm"
        )