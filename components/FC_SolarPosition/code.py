
"""Solar Position: Grasshopper adapter for my_tool.solar."""

# r: compas

import glob
import os
import sys

PACKAGE, VERSION = "my-tool", "{{version}}"


def _package_lib():
    roots = [
        os.path.join(
            os.environ.get("APPDATA", ""),
            "McNeel",
            "Rhinoceros",
            "packages",
        ),
        os.path.expanduser(
            "~/Library/Application Support/McNeel/Rhinoceros/packages"
        ),
    ]

    for root in roots:
        for lib in sorted(
            glob.glob(
                os.path.join(root, "*", PACKAGE, VERSION, "lib")
            ),
            reverse=True,
        ):
            return lib

    return None


_lib = _package_lib()

if _lib and _lib not in sys.path:
    sys.path.insert(0, _lib)


# ---------------------------------------------------------------------------
# Grasshopper / Rhino imports

import Grasshopper  # noqa: E402, F401
import Rhino  # noqa: E402, F401
import System  # noqa: E402, F401
import Rhino.Geometry as rg  # noqa: E402

from ghpythonlib.componentbase import executingcomponent as component  # noqa: E402

from my_tool.solar import run_solar_analysis  # noqa: E402


class FC_SolarPosition(component):

    def RunScript(
        self,
        latitude,
        longitude,
        mode,
        date,
        time,
        timezone,
    ):

        # Required inputs
        if latitude is None or longitude is None:
            return None, None, None, None, None

        # Default values
        mode = mode or "Live"
        timezone = timezone or "Asia/Taipei"

        # Run the pure Python solar core
        result = run_solar_analysis(
            latitude=float(latitude),
            longitude=float(longitude),
            mode=str(mode),
            timezone_name=str(timezone),
            date_value=str(date) if date is not None else None,
            time_value=str(time) if time is not None else None,
        )

        # Convert the sun vector to Rhino geometry
        x, y, z = result["sun_vector"]
        sun_vector = rg.Vector3d(x, y, z)

        # Grasshopper outputs
        return (
            result["altitude"],
            result["azimuth"],
            sun_vector,
            result["is_daylight"],
            result["timestamp"],
        )
