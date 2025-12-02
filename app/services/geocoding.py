from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut


geolocator = Nominatim(user_agent="meetup-finder")


def geocode_address(address):
    """Получает координаты по адресу"""
    try:
        location = geolocator.geocode(address, timeout=10)
        if location:
            return {
                'latitude': location.latitude,
                'longitude': location.longitude,
                'address': location.address
            }
    except GeocoderTimedOut:
        pass
    return None


def reverse_geocode(lat, lon):
    """Получает адрес по координатам"""
    try:
        location = geolocator.reverse(f"{lat}, {lon}", timeout=10)
        if location:
            return location.address
    except GeocoderTimedOut:
        pass
    return None