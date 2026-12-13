from pathlib import Path

from qgis.core import (
    QgsVectorLayer,
    QgsProject,
    QgsField,
    QgsFeature,
    QgsDistanceArea,
    QgsVectorFileWriter
)

from qgis.PyQt.QtCore import QMetaType


# workspace
work_dir = Path(__file__).resolve().parent

input_path = work_dir / "parks.shp"
output_path = work_dir / "convexhull.shp"

print("Input file exists:", input_path.exists())
# load shapefile
player = QgsVectorLayer(
    str(input_path),
    "parks",
    "ogr"
)

if not player.isValid():
    raise RuntimeError("Could not load parks.shp.")

print("Input feature count:", player.featureCount())
print("Input CRS:", player.crs().authid())
print("Input fields:", player.fields().names())
# create output layer
convexhull_layer = QgsVectorLayer(
    "Polygon",
    "convexhull_memory",
    "memory"
)

# hull CRS is same as input
convexhull_layer.setCrs(player.crs())

provider = convexhull_layer.dataProvider()

# define output attributes
provider.addAttributes([
    QgsField(
        "parkname",
        QMetaType.Type.QString,
        len=100
    ),
    QgsField(
        "district",
        QMetaType.Type.Int
    ),
    QgsField(
        "area",
        QMetaType.Type.Double,
        len=20,
        prec=2
    )
])

convexhull_layer.updateFields()
# use the WGS84 ellipsoid
da = QgsDistanceArea()

da.setSourceCrs(
    player.crs(),
    QgsProject.instance().transformContext()
)

da.setEllipsoid("WGS84")
print("\nCONVEX HULL RESULTS")
print("Area units: square meters; ellipsoid: WGS84\n")

count = 0

for parkfeat in player.getFeatures():
    # park geometry
    geom = parkfeat.geometry()

    if geom.isNull() or geom.isEmpty():
        raise ValueError(
            f"Park feature {parkfeat.id()} has no geometry."
        )

    # Construct  convex hull
    ch = geom.convexHull()

    if ch.isNull() or ch.isEmpty():
        raise ValueError(
            f"Could not construct hull for feature {parkfeat.id()}."
        )

    # Measure  convex hull 
    areaCH = da.measureArea(ch)

    # input feature attributes
    parkname = parkfeat.attribute("SITE_NAME")
    district = parkfeat.attribute("DISTRICT")

    # new output feature with the new fields
    f = QgsFeature(convexhull_layer.fields())
    f.setGeometry(ch)
    f.setAttributes([
        parkname,
        district,
        areaCH
    ])

    if not provider.addFeature(f):
        raise RuntimeError(
            f"Could not add the hull for {parkname}."
        )

    count += 1

    print(
        f"{parkname}, district: {district}, "
        f"convex hull area: {areaCH:,.2f} m²"
    )

convexhull_layer.updateExtents()

print(f"\nTotal convex hull features created: {count}")
# export to shp
options = QgsVectorFileWriter.SaveVectorOptions()
options.driverName = "ESRI Shapefile"
options.fileEncoding = "UTF-8"

result = QgsVectorFileWriter.writeAsVectorFormatV3(
    convexhull_layer,
    str(output_path),
    QgsProject.instance().transformContext(),
    options
)

# error code
if result[0] == QgsVectorFileWriter.NoError:
    print(f"\nExport successful: {output_path}")
else:
    raise RuntimeError(f"Export failed: {result}")