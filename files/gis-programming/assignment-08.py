# imports----------------------------------------------------------------------------------

# GIS tools
import arcpy

# needed for math.isnan
import math

from pathlib import Path

# spatial analyst tools like Raster and Con
from arcpy.sa import *


# paths--------------------------------------------------------------------------------
scriptDir = Path.cwd()
dbDir = scriptDir / "Inundation_handout.gdb"

# set workspace
arcpy.env.workspace = str(dbDir)
arcpy.env.overwriteOutput = True


# list rasters----------------------------------------------------------------------------------
rasterList = arcpy.ListRasters()

print(rasterList)


# filter rasters into SLR and SLOSH lists----------------------------------------------------------------------------------
slrList = []
sloshList = []

for rasterName in rasterList:

    if rasterName in ["CG_2ft_SLR", "CG_4ft_SLR", "CG_6ft_SLR"]:
        slrList.append(rasterName)

    if rasterName in ["CG_SLOSH_C1", "CG_SLOSH_C2", "CG_SLOSH_C3"]:
        sloshList.append(rasterName)


# add land use raster----------------------------------------------------------------------------------
luRas = Raster("LURaster")


# create counter----------------------------------------------------------------------------------
combined_count = 0


# start nested loops to combine SLR and SLOSH rasters----------------------------------------------------------------------------------
for slrName in slrList:

    for sloshName in sloshList:

        # take the SLR and SLOSH rasters and convert them to raster objects
        ras1 = Raster(slrName)
        ras2 = Raster(sloshName)

        # extract ft value from SLR raster name
        slrPart = slrName.split("_")[1]

        # extract the category from the SLOSH raster name
        catPart = sloshName.split("_")[-1]

        # create output name
        outName = f"SLR_{slrPart}_SUM_{catPart}"

        # map algebra to sum the SLR and SLOSH rasters
        sumRas = ras1 + ras2

        # save combined raster
        outPath = dbDir / outName
        sumRas.save(str(outPath))

        combined_count += 1


        # get the mean----------------------------------------------------------------------------------------------
        meanResult = arcpy.management.GetRasterProperties(
            str(outPath),
            "MEAN"
        )

        meanValue = float(meanResult.getOutput(0))


        # highly inundated residential areas----------------------------------------------------------------------------------
        # 1 = combined inundation > 4 ft AND residential land use (11)
        # 0 = all other cells
        res4ft = Con(
            (sumRas > 4) & (luRas == 11),
            1,
            0
        )


        # count cells with value 1 using an implicit Raster Cell Iterator--------------------------------------------
        res_count = 0

        for i, j in res4ft:

            if res4ft[i, j] == 1:
                res_count += 1


        # print results for this combined raster---------------------------------------------------------------------
        print(
            f"Raster: {outName}, "
            f"mean value: {meanValue}, "
            f"residential cells > 4ft: {res_count}"
        )


        # create the severity raster ONLY for the first combination:
        # 2 ft SLR + Hurricane Category 1----------------------------------------------------------------------------
        if slrPart == "2ft" and catPart == "C1":

            # retain combined inundation values only for residential cells;
            # non-residential cells become NoData
            temp_ras = Con(
                luRas == 11,
                sumRas
            )

            # get raster info from the temp raster to use for the output raster
            out_resid = Raster(
                temp_ras.getRasterInfo()
            )


            # loop through the temp raster and assign severity values
            for i, j in temp_ras:

                value = temp_ras[i, j]

                # NoData check
                if not math.isnan(value):

                    # severity 1: greater than 0 through 2 ft
                    if value > 0 and value <= 2:
                        out_resid[i, j] = 1

                    # severity 2: greater than 2 through 5 ft
                    elif value > 2 and value <= 5:
                        out_resid[i, j] = 2

                    # severity 3: greater than 5 ft
                    elif value > 5:
                        out_resid[i, j] = 3


            # save the raster
            severityPath = dbDir / "Severity_raster"

            out_resid.save(
                str(severityPath)
            )


# print # of combined layers generated----------------------------------------------------------------------------------
print(
    f"{combined_count} combined layers generated"
)
