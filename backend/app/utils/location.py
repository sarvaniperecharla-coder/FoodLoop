
import math


def calculate_distance(
    latitude1: float,
    longitude1: float,
    latitude2: float,
    longitude2: float
) -> float:

    # Convert degrees into radians
    latitude1 = math.radians(latitude1)
    longitude1 = math.radians(longitude1)

    latitude2 = math.radians(latitude2)
    longitude2 = math.radians(longitude2)

    # Calculate differences
    latitude_difference = latitude2 - latitude1
    longitude_difference = longitude2 - longitude1

    # Apply Haversine formula
    a = (
        math.sin(latitude_difference / 2) ** 2
        + math.cos(latitude1)
        * math.cos(latitude2)
        * math.sin(longitude_difference / 2) ** 2
    )

    c = 2 * math.asin(math.sqrt(a))

    # Earth's radius in kilometres
    earth_radius = 6371

    distance = earth_radius * c

    return round(distance, 2)
