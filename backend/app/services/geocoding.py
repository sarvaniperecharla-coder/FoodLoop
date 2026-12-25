
from functools import lru_cache

from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter


# Initialize OpenStreetMap geocoding service
geolocator = Nominatim(
    user_agent="FoodLoop_Food_Redistribution_Platform"
)


# Allow at least one second between requests
geocode_address = RateLimiter(
    geolocator.geocode,
    min_delay_seconds=1,
    max_retries=1,
    error_wait_seconds=2,
    swallow_exceptions=False
)


@lru_cache(maxsize=500)
def get_coordinates(address: str, fallback_address: str = None):
    """
    Get approximate coordinates for a pickup location.

    Try the locality-level address first.
    If that fails, try the complete pickup address.
    """

    if not address or not address.strip():
        return None

    addresses_to_try = []

    # Prefer locality-level coordinates
    if fallback_address and fallback_address.strip():
        addresses_to_try.append(fallback_address.strip())

    # Try the complete address if necessary
    addresses_to_try.append(address.strip())

    # Remove duplicate addresses
    addresses_to_try = list(dict.fromkeys(addresses_to_try))

    for search_address in addresses_to_try:
        try:
            location = geocode_address(
                search_address,
                timeout=15
            )

            if location is not None:
                return {
                    "latitude": location.latitude,
                    "longitude": location.longitude
                }

        except Exception:
            continue

    return None
