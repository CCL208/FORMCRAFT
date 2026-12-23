
"""Pareto Optimization: Grasshopper adapter for FORMCRAFT."""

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


# Grasshopper / Rhino imports
import Grasshopper  # noqa: E402, F401
import Rhino  # noqa: E402, F401
import System  # noqa: E402, F401

from ghpythonlib.componentbase import executingcomponent as component  # noqa: E402

from my_tool.shading import create_shading_evaluator  # noqa: E402
from my_tool.optimization import run_optimization  # noqa: E402


class FC_ParetoOptimization(component):

    def RunScript(
        self,
        latitude,
        longitude,
        date,
        start_time,
        end_time,
        interval_minutes,
        facade_width,
        facade_height,
        width_values,
        depth_values,
    ):

        # Check required inputs
        if any(
            value is None
            for value in (
                latitude,
                longitude,
                date,
                start_time,
                end_time,
                interval_minutes,
                facade_width,
                facade_height,
                width_values,
                depth_values,
            )
        ):
            return None, None, None, None, None, None

        width_values = list(width_values)
        depth_values = list(depth_values)

        if not width_values or not depth_values:
            return None, None, None, None, None, None

        # Create the shading evaluator
        evaluate_design = create_shading_evaluator(
            latitude=float(latitude),
            longitude=float(longitude),
            date_value=str(date),
            start_time=str(start_time),
            end_time=str(end_time),
            interval_minutes=int(interval_minutes),
            facade_width=float(facade_width),
            facade_height=float(facade_height),
        )

        # Run multi-objective optimization
        results = run_optimization(
            width_values=width_values,
            depth_values=depth_values,
            evaluate_design=evaluate_design,
        )

        all_results = results["all_results"]
        pareto_front = results["pareto_front"]

        # Extract Pareto data for Grasshopper outputs
        pareto_width = [
            item["width"] for item in pareto_front
        ]

        pareto_depth = [
            item["depth"] for item in pareto_front
        ]

        pareto_panel_area = [
            item["panel_area"] for item in pareto_front
        ]

        pareto_shadow_area = [
            item["average_shadow_area"] for item in pareto_front
        ]

        return (
            all_results,
            pareto_front,
            pareto_width,
            pareto_depth,
            pareto_panel_area,
            pareto_shadow_area,
        )
