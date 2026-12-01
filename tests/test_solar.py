
import math
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from my_tool.solar import (
    calculate_sun_position,
    get_current_datetime,
    resolve_solar_datetime,
    run_solar_analysis,
)


def test_sun_vector_is_unit_length():
    result = calculate_sun_position(
        22.997, 120.219,
        datetime(2026, 6, 21, 12, 0, tzinfo=ZoneInfo("Asia/Taipei"))
    )

    x, y, z = result["sun_vector"]
    length = math.sqrt(x*x + y*y + z*z)

    assert length == pytest.approx(1.0)


def test_sun_altitude_is_within_valid_range():
    result = calculate_sun_position(
        22.997, 120.219,
        datetime(2026, 6, 21, 12, 0, tzinfo=ZoneInfo("Asia/Taipei"))
    )

    assert -90 <= result["altitude"] <= 90


def test_sun_azimuth_is_within_valid_range():
    result = calculate_sun_position(
        22.997, 120.219,
        datetime(2026, 6, 21, 12, 0, tzinfo=ZoneInfo("Asia/Taipei"))
    )

    assert 0 <= result["azimuth"] < 360


def test_sun_vector_matches_angles():
    result = calculate_sun_position(
        22.997, 120.219,
        datetime(2026, 6, 21, 12, 0, tzinfo=ZoneInfo("Asia/Taipei"))
    )

    altitude = math.radians(result["altitude"])
    azimuth = math.radians(result["azimuth"])

    expected = (
        math.cos(altitude) * math.sin(azimuth),
        math.cos(altitude) * math.cos(azimuth),
        math.sin(altitude),
    )

    assert result["sun_vector"] == pytest.approx(expected)


@pytest.mark.parametrize(
    "latitude, longitude",
    [
        (91, 120),
        (-91, 120),
        (22, 181),
        (22, -181),
    ],
)
def test_rejects_invalid_coordinates(latitude, longitude):
    when = datetime(
        2026, 6, 21, 12, 0,
        tzinfo=ZoneInfo("Asia/Taipei")
    )

    with pytest.raises(ValueError):
        calculate_sun_position(latitude, longitude, when)


def test_rejects_naive_datetime():
    when = datetime(2026, 6, 21, 12, 0)

    with pytest.raises(ValueError):
        calculate_sun_position(22.997, 120.219, when)

def test_get_current_datetime():
    result = get_current_datetime("Asia/Taipei")

    assert result.tzinfo is not None
    assert result.utcoffset().total_seconds() == 8 * 3600


def test_resolve_live_mode():
    result = resolve_solar_datetime("Live")

    assert result.tzinfo is not None


def test_resolve_specified_mode():
    result = resolve_solar_datetime(
        "Specified",
        "Asia/Taipei",
        "2026-06-21",
        "12:00",
    )

    assert result.year == 2026
    assert result.month == 6
    assert result.day == 21
    assert result.hour == 12
    assert result.minute == 0
    assert result.utcoffset().total_seconds() == 8 * 3600


def test_specified_mode_requires_date_and_time():
    with pytest.raises(ValueError):
        resolve_solar_datetime("Specified")


def test_rejects_invalid_mode():
    with pytest.raises(ValueError):
        resolve_solar_datetime("Automatic")

def test_run_solar_analysis_live_mode():
    result = run_solar_analysis(
        latitude=22.997,
        longitude=120.219,
        mode="Live",
    )

    assert "altitude" in result
    assert "azimuth" in result
    assert "sun_vector" in result
    assert "is_daylight" in result
    assert "timestamp" in result


def test_run_solar_analysis_specified_mode():
    result = run_solar_analysis(
        latitude=22.997,
        longitude=120.219,
        mode="Specified",
        timezone_name="Asia/Taipei",
        date_value="2026-06-21",
        time_value="12:00",
    )

    assert result["altitude"] > 0
    assert 0 <= result["azimuth"] < 360
    assert result["is_daylight"] is True


def test_run_solar_analysis_rejects_invalid_mode():
    with pytest.raises(ValueError):
        run_solar_analysis(
            latitude=22.997,
            longitude=120.219,
            mode="Automatic",
        )


def test_run_solar_analysis_rejects_invalid_coordinates():
    with pytest.raises(ValueError):
        run_solar_analysis(
            latitude=91,
            longitude=120,
            mode="Specified",
            date_value="2026-06-21",
            time_value="12:00",
        )
