"""
Location service using OpenStreetMap Nominatim API.
Provides reverse geocoding to convert GPS coordinates to addresses.
"""

from decimal import Decimal
from typing import Optional

import httpx


class LocationService:
    """Service for location-based operations."""

    # Nominatim API endpoint (free, no API key required)
    NOMINATIM_URL = "https://nominatim.openstreetmap.org/reverse"

    # User agent required by Nominatim
    USER_AGENT = "ChronosWork/1.0 (FastAPI)"

    @staticmethod
    def is_valid_coordinates(latitude: Optional[Decimal], longitude: Optional[Decimal]) -> bool:
        """
        Validate GPS coordinates.

        Args:
            latitude: Latitude value
            longitude: Longitude value

        Returns:
            True if coordinates are valid, False otherwise
        """
        if latitude is None or longitude is None:
            return False

        # Convert to float for comparison
        lat = float(latitude)
        lon = float(longitude)

        # Valid ranges: latitude [-90, 90], longitude [-180, 180]
        return -90 <= lat <= 90 and -180 <= lon <= 180

    @staticmethod
    async def get_address_from_coordinates(
        latitude: Decimal, longitude: Decimal
    ) -> str:
        """
        Get address from GPS coordinates using reverse geocoding.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate

        Returns:
            Human-readable address string

        Example:
            >>> address = await LocationService.get_address_from_coordinates(
            ...     Decimal("-23.550520"),
            ...     Decimal("-46.633308")
            ... )
            >>> print(address)
            'Avenida Paulista, Bela Vista, São Paulo, Brasil'
        """
        # Validate coordinates
        if not LocationService.is_valid_coordinates(latitude, longitude):
            return f"Coordenadas: {latitude}, {longitude}"

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    LocationService.NOMINATIM_URL,
                    params={
                        "lat": str(latitude),
                        "lon": str(longitude),
                        "format": "json",
                        "addressdetails": "1",
                        "accept-language": "pt-BR",
                    },
                    headers={
                        "User-Agent": LocationService.USER_AGENT,
                    },
                    timeout=10.0,  # 10 second timeout
                )

                if response.status_code == 200:
                    data = response.json()

                    # Try to build a readable address
                    address_parts = []

                    # Get address components
                    address = data.get("address", {})

                    # Add road/street
                    if "road" in address:
                        address_parts.append(address["road"])
                    elif "pedestrian" in address:
                        address_parts.append(address["pedestrian"])

                    # Add suburb/neighbourhood
                    if "suburb" in address:
                        address_parts.append(address["suburb"])
                    elif "neighbourhood" in address:
                        address_parts.append(address["neighbourhood"])

                    # Add city
                    if "city" in address:
                        address_parts.append(address["city"])
                    elif "town" in address:
                        address_parts.append(address["town"])
                    elif "village" in address:
                        address_parts.append(address["village"])

                    # Add state
                    if "state" in address:
                        address_parts.append(address["state"])

                    # Add country
                    if "country" in address:
                        address_parts.append(address["country"])

                    # Build final address
                    if address_parts:
                        return ", ".join(address_parts)
                    else:
                        # Fallback to display_name
                        return data.get("display_name", f"Coordenadas: {latitude}, {longitude}")

                else:
                    print(f"Nominatim API error: {response.status_code}")
                    return f"Coordenadas: {latitude}, {longitude}"

        except httpx.TimeoutException:
            print("Nominatim API timeout")
            return f"Coordenadas: {latitude}, {longitude}"
        except Exception as e:
            print(f"Error getting address from coordinates: {e}")
            return f"Coordenadas: {latitude}, {longitude}"
