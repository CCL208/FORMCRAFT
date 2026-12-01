
"""Solar position calculation for FORMCRAFT.

This module contains pure Python calculations.
It does not depend on Rhino or Grasshopper.
"""

import math
from datetime import datetime, timezone,timedelta
from zoneinfo import ZoneInfo


def calculate_sun_position(latitude, longitude, when):
    """Calculate the sun position for a geographic location and time.

    Parameters
    ----------
    latitude : float
        Latitude in degrees. North is positive.
    longitude : float
        Longitude in degrees. East is positive.
    when : datetime
        Timezone-aware datetime.

    Returns
    -------
    dict
        Solar altitude, azimuth, direction vector and timestamp.
    """

    # 1. Validate inputs
    if not -90 <= latitude <= 90:
        raise ValueError("latitude must be between -90 and 90")

    if not -180 <= longitude <= 180:
        raise ValueError("longitude must be between -180 and 180")

    if not isinstance(when, datetime):
        raise TypeError("when must be a datetime")

    if when.tzinfo is None or when.utcoffset() is None:
        raise ValueError("when must be timezone-aware")

    # 2. Convert local time to UTC
    utc_time = when.astimezone(timezone.utc)

    year = utc_time.year
    day_of_year = utc_time.timetuple().tm_yday

    hour = (
        utc_time.hour
        + utc_time.minute / 60
        + utc_time.second / 3600
        + utc_time.microsecond / 3600000000
    )

    # 3. Calculate fractional year (radians)
    days_in_year = 366 if (
        year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    ) else 365

    gamma = (
        2 * math.pi / days_in_year
    ) * (day_of_year - 1 + (hour - 12) / 24)

    # 4. Equation of time (minutes)
    equation_of_time = 229.18 * (
        0.000075
        + 0.001868 * math.cos(gamma)
        - 0.032077 * math.sin(gamma)
        - 0.014615 * math.cos(2 * gamma)
        - 0.040849 * math.sin(2 * gamma)
    )

    # 5. Solar declination (radians)
    declination = (
        0.006918
        - 0.399912 * math.cos(gamma)
        + 0.070257 * math.sin(gamma)
        - 0.006758 * math.cos(2 * gamma)
        + 0.000907 * math.sin(2 * gamma)
        - 0.002697 * math.cos(3 * gamma)
        + 0.00148 * math.sin(3 * gamma)
    )

    # 6. True solar time (minutes)
    utc_minutes = hour * 60

    true_solar_time = (
        utc_minutes
        + equation_of_time
        + 4 * longitude
    ) % 1440

    # 7. Solar hour angle (radians)
    hour_angle = math.radians(true_solar_time / 4 - 180)

    lat_rad = math.radians(latitude)

    # 8. Solar altitude
    sin_altitude = (
        math.sin(lat_rad) * math.sin(declination)
        + math.cos(lat_rad)
        * math.cos(declination)
        * math.cos(hour_angle)
    )

    sin_altitude = max(-1.0, min(1.0, sin_altitude))
    altitude = math.asin(sin_altitude)

    # 9. Solar azimuth (north = 0, clockwise)
    azimuth = math.atan2(
        math.sin(hour_angle),
        math.cos(hour_angle) * math.sin(lat_rad)
        - math.tan(declination) * math.cos(lat_rad)
    ) + math.pi

    azimuth = azimuth % (2 * math.pi)

    # 10. Convert angles to degrees
    altitude_deg = math.degrees(altitude)
    azimuth_deg = math.degrees(azimuth)

    # 11. Convert angles to a unit direction vector
    x = math.cos(altitude) * math.sin(azimuth)
    y = math.cos(altitude) * math.cos(azimuth)
    z = math.sin(altitude)

    return {
        "altitude": altitude_deg,
        "azimuth": azimuth_deg,
        "sun_vector": (x, y, z),
        "is_daylight": altitude_deg > 0,
        "timestamp": when.isoformat(),
    }

def get_current_datetime(timezone_name="Asia/Taipei"):
    """Get the current datetime in the specified timezone."""
    tz = _get_timezone(timezone_name)
    return datetime.now(tz)


def resolve_solar_datetime(
    mode,
    timezone_name="Asia/Taipei",
    date_value=None,
    time_value=None,
):
    """Resolve the datetime used for solar position calculation."""

    if mode not in ("Live", "Specified"):
        raise ValueError("mode must be 'Live' or 'Specified'")

    tz = _get_timezone(timezone_name)

    if mode == "Live":
        return datetime.now(tz)

    if date_value is None or time_value is None:
        raise ValueError(
            "date_value and time_value are required in Specified mode"
        )

    try:
        local_datetime = datetime.strptime(
            "{} {}".format(date_value, time_value),
            "%Y-%m-%d %H:%M",
        )
    except ValueError:
        raise ValueError(
            "date_value must be YYYY-MM-DD and time_value must be HH:MM"
        )

    return local_datetime.replace(tzinfo=tz)

def run_solar_analysis(
    latitude,
    longitude,
    mode="Live",
    timezone_name="Asia/Taipei",
    date_value=None,
    time_value=None,
):
    """Run a complete solar position analysis.

    Parameters
    ----------
    latitude : float
        Geographic latitude.
    longitude : float
        Geographic longitude.
    mode : str
        "Live" or "Specified".
    timezone_name : str
        IANA timezone name.
    date_value : str, optional
        Date in YYYY-MM-DD format.
    time_value : str, optional
        Time in HH:MM format.

    Returns
    -------
    dict
        Complete solar position analysis result.
    """

    # 1. Resolve the datetime
    when = resolve_solar_datetime(
        mode=mode,
        timezone_name=timezone_name,
        date_value=date_value,
        time_value=time_value,
    )

    # 2. Calculate the sun position
    result = calculate_sun_position(
        latitude=latitude,
        longitude=longitude,
        when=when,
    )

    # 3. Return the complete result
    return result

def _get_timezone(timezone_name):
    """Get timezone, using fixed UTC+8 for Taiwan."""
    if timezone_name == "Asia/Taipei":
        return timezone(
            timedelta(hours=8),
            name="Asia/Taipei",
        )

    return ZoneInfo(timezone_name)
