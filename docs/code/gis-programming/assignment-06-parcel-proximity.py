import arcpy
import math
from pathlib import Path



# Set up file paths


scriptDir = Path.cwd()
dbDir = scriptDir / "PropertyAppraiser.gdb"

properties = dbDir / "Properties"
schools = dbDir / "Schools"


# Remove records where LotSize = 0


fields = ["LotSize"]
sqlwhere = "LotSize = 0"

with arcpy.da.UpdateCursor(
    str(properties),
    fields,
    sqlwhere
) as cursor:

    for row in cursor:
        cursor.deleteRow()


# Find high-density hotels worth more than $3 million

sqlwhere = """
Zoning = '5002 - HOTELS & MOTELS - GENERAL High Density'
AND Total > 3000000
"""

fields = ("Folio", "Total")

count = 0

with arcpy.da.SearchCursor(
    str(properties),
    fields,
    sqlwhere
) as cursor:

    for row in cursor:

        folio = row[0]
        val = row[1]

        print(f"Folio {folio} has a total value of {val}")

        count += 1


print(
    f"Total number of hotels in high density zoning worth > $3 mio.: {count}"
)



# Add x_centroid and y_centroid fields


fnx = "x_centroid"
fny = "y_centroid"

# Get existing fields so the program can safely be run again
existing_fields = [field.name for field in arcpy.ListFields(str(properties))]

if fnx not in existing_fields:
    arcpy.management.AddField(
        str(properties),
        fnx,
        "DOUBLE"
    )

if fny not in existing_fields:
    arcpy.management.AddField(
        str(properties),
        fny,
        "DOUBLE"
    )



# Calculate and store parcel centroid coordinates


fields = ("SHAPE@XY", fnx, fny)

with arcpy.da.UpdateCursor(
    str(properties),
    fields
) as cursor:

    for row in cursor:

        # SHAPE@XY returns (X, Y)
        x = row[0][0]
        y = row[0][1]

        # Put X into x_centroid
        row[1] = x

        # Put Y into y_centroid
        row[2] = y

        # Save changes to the record
        cursor.updateRow(row)


# Get Somerset Gables Academy coordinates


school_fields = ("POINT_X", "POINT_Y")

school_sql = "NAME = 'Somerset Gables Academy'"

school_x = None
school_y = None

with arcpy.da.SearchCursor(
    str(schools),
    school_fields,
    school_sql
) as cursor:

    for row in cursor:

        school_x = row[0]
        school_y = row[1]


# Make sure the school was found
if school_x is None or school_y is None:
    raise ValueError("Somerset Gables Academy was not found.")




# Count parcels within 200 meters of the school


fields = ("Folio", "x_centroid", "y_centroid")

near_count = 0

with arcpy.da.SearchCursor(
    str(properties),
    fields
) as cursor:

    for row in cursor:

        folio = row[0]
        property_x = row[1]
        property_y = row[2]

        # Pythagorean 
        dist = math.sqrt(
            (property_x - school_x) ** 2
            +
            (property_y - school_y) ** 2
        )

        if dist < 200:
            near_count += 1


print(
    f"Number of folios within 200m from Somerset Gables Academy: {near_count}"
)