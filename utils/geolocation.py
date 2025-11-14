"""
Free geolocation utilities using browser API and OpenStreetMap
No paid services required - completely free!
"""
import requests
import time
from typing import Optional, Dict, Tuple, Any
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
import math

# Use OpenStreetMap Nominatim (completely free, no API key needed)
# Rate limit: 1 request per second
geolocator = Nominatim(user_agent="hr_connect_app")

def get_address_from_coordinates(latitude: float, longitude: float) -> Optional[str]:
    """
    Get address from coordinates using OpenStreetMap Nominatim (FREE).
    
    Args:
        latitude: Latitude coordinate
        longitude: Longitude coordinate
    
    Returns:
        Address string or None if not found
    """
    try:
        # Respect rate limit (1 request per second)
        time.sleep(1)
        
        location = geolocator.reverse(f"{latitude}, {longitude}", timeout=10)
        if location:
            return location.address
    except (GeocoderTimedOut, GeocoderServiceError, Exception) as e:
        print(f"Geocoding error: {str(e)}")
    
    return None

def get_coordinates_from_address(address: str) -> Optional[Tuple[float, float]]:
    """
    Get coordinates from address using OpenStreetMap Nominatim (FREE).
    
    Args:
        address: Address string
    
    Returns:
        Tuple of (latitude, longitude) or None if not found
    """
    try:
        # Respect rate limit
        time.sleep(1)
        
        location = geolocator.geocode(address, timeout=10)
        if location:
            return (location.latitude, location.longitude)
    except (GeocoderTimedOut, GeocoderServiceError, Exception) as e:
        print(f"Geocoding error: {str(e)}")
    
    return None

def get_location_by_ip() -> Optional[Dict[str, Any]]:
    """
    Get approximate location using IP address (FREE).
    Uses ip-api.com (free, no API key, 45 requests/minute).
    This is the primary method for Streamlit applications.
    
    Returns:
        Dict with 'latitude', 'longitude', and location details or None
    """
    try:
        # Use ip-api.com free service (no API key needed)
        response = requests.get('http://ip-api.com/json/', timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                return {
                    'latitude': float(data.get('lat', 0)),
                    'longitude': float(data.get('lon', 0)),
                    'city': data.get('city'),
                    'country': data.get('country'),
                    'region': data.get('regionName'),
                    'zip': data.get('zip'),
                    'isp': data.get('isp'),
                    'timezone': data.get('timezone')
                }
    except requests.exceptions.Timeout:
        print("IP geolocation timeout - service may be slow")
    except Exception as e:
        print(f"IP geolocation error: {str(e)}")
    
    return None

def format_location_string(latitude: float, longitude: float, address: str = None) -> str:
    """
    Format location as a readable string.
    
    Args:
        latitude: Latitude
        longitude: Longitude
        address: Optional address string
    
    Returns:
        Formatted location string
    """
    if address:
        return f"{address} ({latitude:.6f}, {longitude:.6f})"
    return f"Lat: {latitude:.6f}, Long: {longitude:.6f}"

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate distance between two coordinates in kilometers using Haversine formula.
    
    Args:
        lat1, lon1: First point coordinates
        lat2, lon2: Second point coordinates
    
    Returns:
        Distance in kilometers
    """
    # Convert to radians
    lat1_rad, lon1_rad, lat2_rad, lon2_rad = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    # Earth radius in kilometers
    R = 6371
    distance = R * c
    
    return distance

def is_within_radius(
    lat1: float, lon1: float, 
    lat2: float, lon2: float, 
    radius_km: float = 1.0
) -> bool:
    """
    Check if two coordinates are within a specified radius.
    Useful for verifying employee is at office location.
    
    Args:
        lat1, lon1: Employee location
        lat2, lon2: Office location
        radius_km: Allowed radius in kilometers
    
    Returns:
        True if within radius, False otherwise
    """
    distance = calculate_distance(lat1, lon1, lat2, lon2)
    return distance <= radius_km

def get_location_info(latitude: float, longitude: float) -> Dict[str, Any]:
    """
    Get comprehensive location information.
    
    Args:
        latitude: Latitude coordinate
        longitude: Longitude coordinate
    
    Returns:
        Dictionary with location information
    """
    address = get_address_from_coordinates(latitude, longitude)
    
    return {
        'latitude': latitude,
        'longitude': longitude,
        'address': address,
        'formatted': format_location_string(latitude, longitude, address)
    }

