import csv
from datetime import datetime
from pathlib import Path

import geopandas as gpd
from shapely.geometry import LineString

# Locate CSV
work_dir = Path(__file__).resolve().parent
csv_path = work_dir / "gps_track.csv"

print("CSV location:", csv_path)
print("CSV exists:", csv_path.exists())

#create activity handler class
class ActivityHandler:
    def __init__(self):
        self.input_crs = "EPSG:4326"
        self.measurement_crs = "EPSG:32617"

    def build_path(self, points):
        #require at least two valid long/lat pairs.
        if len(points) < 2:
            raise ValueError("The path requires at least two valid points.")

        for longitude, latitude in points:
            if not (-180 <= longitude <= 180 and -90 <= latitude <= 90):
                raise ValueError("Invalid longitude or latitude.")

        #connect the coordinates in their supplied order
        line = LineString(points)

        print("Points used to build the path:", len(points))
        return line
    def calculate_stats(self, line, start_time, end_time):
        # Calculate total elapsed time, including any pauses.
        elapsed_seconds = (end_time - start_time).total_seconds()

        if elapsed_seconds <= 0:
            raise ValueError("Elapsed time must be greater than zero.")

        elapsed_hours = elapsed_seconds / 3600
        elapsed_minutes = elapsed_seconds / 60

        # transform WGS84 coordinates to UTM
        line_geoseries = gpd.GeoSeries([line], crs=self.input_crs)
        projected_line = line_geoseries.to_crs(self.measurement_crs)

        #convert meters to miles.
        distance_miles = projected_line.length.iloc[0] / 1609.344

        if distance_miles <= 0:
            raise ValueError("Distance must be greater than zero.")

        average_speed = distance_miles / elapsed_hours
        average_pace = elapsed_minutes / distance_miles

        stats = {
            "dist_mi": distance_miles,
            "avg_mph": average_speed,
            "pace_min": average_pace
        }

        print(f"Elapsed time: {elapsed_minutes:.2f} minutes")
        print(f"Distance: {distance_miles:.3f} miles")
        print(f"Average speed: {average_speed:.3f} miles/hour")
        print(f"Average pace: {average_pace:.3f} minutes/mile")

        return stats
    def get_centroid(self, geometry):
        if geometry.is_empty:
            raise ValueError("Cannot calculate the centroid of empty geometry.")

        centroid = geometry.centroid

        print("Centroid coordinate system: WGS84 (EPSG:4326)")
        print(f"Centroid longitude: {centroid.x:.6f}")
        print(f"Centroid latitude: {centroid.y:.6f}")

        return centroid
    def export_activity(self, path, stats):
        # Create one row containing the statistics and route geometry.
        activity = gpd.GeoDataFrame(
            [stats],
            geometry=[path],
            crs=self.input_crs
        )

        #save to same directory as the script
        output_path = work_dir / "activity.shp"

        activity.to_file(
            output_path,
            driver="ESRI Shapefile",
            index=False
        )

        print("Shapefile saved to:", output_path)
        print(activity[["dist_mi", "avg_mph", "pace_min"]])

        return activity

if __name__ == "__main__":
#read timestamps and coordinates
    records = []

    with csv_path.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)

        for row in reader:
            timestamp = datetime.strptime(
                row["time"],
                "%Y/%m/%d %H:%M:%S.%f"
            )

            longitude = float(row["longitude"])
            latitude = float(row["latitude"])

            records.append((timestamp, (longitude, latitude)))

    # Sort chronologically 
    records.sort(key=lambda record: record[0])

    # Create lists of coordinates and timestamps
    coordinate_list = [record[1] for record in records]
    timestamps = [record[0] for record in records]

    print("Number of GPS records:", len(records))
    print("Start time:", timestamps[0])
    print("End time:", timestamps[-1])
    print("First coordinate:", coordinate_list[0])

    # Create an instance of the class
    handler = ActivityHandler()

    # Build the route using the sorted coordinates
    activity_path = handler.build_path(coordinate_list)

    print("Geometry type:", activity_path.geom_type)
    print("Geometry is valid:", activity_path.is_valid)

    # Calculate statistics using the first and last recorded times
    activity_stats = handler.calculate_stats(
        activity_path,
        timestamps[0],
        timestamps[-1]
    )

    # Find the centroid of the original WGS84 route
    activity_centroid = handler.get_centroid(activity_path)

    print("Centroid geometry type:", activity_centroid.geom_type)

    # Export the route and its statistics
    activity_gdf = handler.export_activity(
        activity_path,
        activity_stats
    )