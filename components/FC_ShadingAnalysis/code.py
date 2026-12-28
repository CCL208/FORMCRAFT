
"""Shading Analysis: Grasshopper adapter for my_tool.shading."""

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

from ghpythonlib.componentbase import executingcomponent as component  # noqa: E402

from my_tool.shading import analyze_shading_over_time  # noqa: E402


class FC_ShadingAnalysis(component):

    def RunScript(
        self,
        Latitude,
        Longitude,
        Date,
        StartTime,
        EndTime,
        Interval,
        FacadeWidth,
        FacadeHeight,
        PanelWidth,
        PanelDepth,
        Timezone,
    ):

        # Required inputs
        required = [
            Latitude,
            Longitude,
            Date,
            StartTime,
            EndTime,
            Interval,
            FacadeWidth,
            FacadeHeight,
            PanelWidth,
            PanelDepth,
        ]

        if any(value is None for value in required):
            return None, None, None

        # Default values
        Timezone = Timezone or "Asia/Taipei"

        # Run the pure Python shading core

        result = analyze_shading_over_time(
            latitude=float(Latitude),
            longitude=float(Longitude),
            date_value=str(Date),
            start_time=str(StartTime),
            end_time=str(EndTime),
            interval_minutes=int(Interval),
            facade_width=float(FacadeWidth),
            facade_height=float(FacadeHeight),
            panel_width=float(PanelWidth),
            panel_depth=float(PanelDepth),
            timezone_name=str(Timezone),
        )

        # Extract individual sample areas
        sample_areas = [
            sample["shaded_area"]
            for sample in result["samples"]
        ]

        return (
            result["average_shaded_area"],
            result["sample_count"],
            sample_areas,
        )
