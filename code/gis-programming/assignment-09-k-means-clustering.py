###INSTRUCTIONS - MAKING A CLUSTER SCRIPT TOOL FOR AGP---------------------------------------
#Choose one crime category
#        ↓
#Select only those crime points
#        ↓
#Check whether cluster number is valid
#        ↓
#K-means cluster points using X_pr and Y_pr
#        ↓
#Create SF_Crimes_KMeans
#        ↓
#Join DayOfWeek back onto clustered output
#        ↓
#Loop through each cluster
#        ↓
#Count Sunday crimes
#        ↓
#Report % Sunday crime for each cluster

#Code starts here:

### ASSIGNMENT 9 - CRIME CLUSTER SCRIPT TOOL --------------------------------------------

#imports
import arcpy
import sys
from pathlib import Path


#paths

arcpy.env.overwriteOutput = True

# Use the location of this .py file instead of the current terminal directory.
# This is more reliable when the script is launched from an ArcGIS Pro Script Tool.
scriptDir = Path(__file__).resolve().parent
dbDir = scriptDir / "Crimes.gdb"

arcpy.env.workspace = str(dbDir)


# ---------------------------------------------------------------------------------------
# READ SCRIPT TOOL PARAMETERS
# Parameter 0 = Input Features
# Parameter 1 = Crime Category
# Parameter 2 = Number of Clusters
# ---------------------------------------------------------------------------------------

# read parameters
param0 = arcpy.GetParameterAsText(0)
param1 = arcpy.GetParameterAsText(1)
param2 = arcpy.GetParameterAsText(2)

# if parameters, use them, if blank, run in vscode
running_as_tool = bool(param0 or param1 or param2)

if running_as_tool:
    inputFC = param0
    crimeCategory = param1

    if param2 == "":
        arcpy.AddError("Number of Clusters is required.")
        sys.exit()

    nrCluster = int(param2)

else:
    # Development/test values used only when running this .py file directly
    inputFC = "SF_Crimes"
    crimeCategory = "ROBBERY"
    nrCluster = 7

    print("Running in VS Code test mode:")
    print(f"Input Features: {inputFC}")
    print(f"Crime Category: {crimeCategory}")
    print(f"Number of Clusters: {nrCluster}")


# Get information 
# catalogPath points to th source feature class.
inputDesc = arcpy.Describe(inputFC)
originalFC = inputDesc.catalogPath
inputName = inputDesc.baseName


#select the crime category

sqlQuery = f"Category = '{crimeCategory}'"

selCrimes = arcpy.management.SelectLayerByAttribute(
    inputFC,
    "NEW_SELECTION",
    sqlQuery
).getOutput(0)


#count crimes and validate # of clusters

fcount = arcpy.management.GetCount(selCrimes)
n = int(fcount.getOutput(0))

# Stop if the selected category has no records.
if n == 0:
    arcpy.AddError(
        f"No crime records were found for category: {crimeCategory}"
    )
    sys.exit()

# Assignment rule: maximum clusters = number of selected crimes - 1
maxClusters = n - 1

if nrCluster < 2 or nrCluster > maxClusters:

    arcpy.AddError(
        f"The number of clusters needs to be between 2 and {maxClusters}"
    )

    sys.exit()


#k means fields

xf = "X_pr"
yf = "Y_pr"

analysisFields = [xf, yf]


#output feature class name

outName = inputName + "_KMeans"
outFC = dbDir / outName


#run k means clustering

kmResult = arcpy.stats.MultivariateClustering(
    selCrimes,
    str(outFC),
    analysisFields,
    "K_MEANS",
    "RANDOM_SEED_LOCATIONS",
    None,
    nrCluster
)


#create feature layer from k means output

kmLayer = arcpy.management.MakeFeatureLayer(
    kmResult.getOutput(0),
    "kmLayer"
).getOutput(0)


#join day of week back onto the clustered output so we can analyze it

arcpy.management.JoinField(
    kmLayer,
    "SOURCE_ID",
    originalFC,
    "OBJECTID",
    ["DayOfWeek"]
)


#loop through each cluster and count the number of Sunday crimes

for c in range(1, nrCluster + 1):

    # Select the current cluster.
    sqlwhere = f'"CLUSTER_ID" = {c}'

    selCluster = arcpy.management.SelectLayerByAttribute(
        kmLayer,
        "NEW_SELECTION",
        sqlwhere
    ).getOutput(0)

    # Count all crimes in this cluster.
    clusterTotal = int(
        arcpy.management.GetCount(selCluster).getOutput(0)
    )

    sundayCount = 0

    # Count records where DayOfWeek is Sunday.
    with arcpy.da.SearchCursor(
        selCluster,
        ["DayOfWeek"]
    ) as cursor:

        for row in cursor:

            if row[0] == "Sunday":
                sundayCount += 1

    # Avoid division by zero, although normally every generated cluster
    # should contain at least one feature.
    if clusterTotal > 0:

        percentage = (
            sundayCount / clusterTotal
        ) * 100

        message = (
            f"Cluster {c} has {percentage:.1f} % of "
            f"{crimeCategory} crimes on Sunday"
        )

        if running_as_tool:
            arcpy.AddMessage(message)
        else:
            print(message)


#final message

final_message = (
    f"Crime clustering completed: {nrCluster} clusters created for {crimeCategory}."
)

if running_as_tool:
    arcpy.AddMessage(final_message)
else:
    print(final_message)
