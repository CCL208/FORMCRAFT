
from my_tool.solar import run_solar_analysis


result = run_solar_analysis(
    latitude=22.997,
    longitude=120.219,
    mode="Specified",
    timezone_name="Asia/Taipei",
    date_value="2026-06-21",
    time_value="15:00",
)

print("=== FORMCRAFT Solar Check ===")
print("Location: Tainan")
print("Date: 2026-06-21 12:00")
print("Altitude:", result["altitude"], "degrees")
print("Azimuth:", result["azimuth"], "degrees")
print("Sun Vector:", result["sun_vector"])
print("Is Daylight:", result["is_daylight"])
print("Timestamp:", result["timestamp"])
