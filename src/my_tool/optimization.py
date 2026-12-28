
import math


def calculate_panel_area(width, depth):
    """Calculate the area of a rectangular shading panel.

    Parameters
    ----------
    width : float
        Panel width in meters.
    depth : float
        Panel depth in meters.

    Returns
    -------
    float
        Panel area in square meters.
    """
    if not math.isfinite(width) or not math.isfinite(depth):
        raise ValueError("Width and depth must be finite numbers.")

    if width <= 0 or depth <= 0:
        raise ValueError("Width and depth must be positive.")

    return width * depth


def run_grid_search(width_values, depth_values, evaluate_design):
    """Evaluate all combinations of panel width and depth.

    Parameters
    ----------
    width_values : iterable
        Candidate panel widths in meters.
    depth_values : iterable
        Candidate panel depths in meters.
    evaluate_design : callable
        Function that takes (width, depth) and returns
        the average shadow area in square meters.

    Returns
    -------
    list of dict
        Evaluation results for every design combination.
    """
    if not callable(evaluate_design):
        raise ValueError("evaluate_design must be a function.")

    results = []

    # Convert inputs to lists so they can be reused.
    width_values = list(width_values)
    depth_values = list(depth_values)

    for width in width_values:
        for depth in depth_values:
            panel_area = calculate_panel_area(width, depth)

            shadow_area = evaluate_design(width, depth)

            if not math.isfinite(shadow_area) or shadow_area < 0:
                raise ValueError(
                    "Shadow area must be finite and non-negative."
                )

            result = {
                "width": width,
                "depth": depth,
                "panel_area": panel_area,
                "average_shadow_area": shadow_area,
            }

            results.append(result)

    return results


def find_pareto_front(results):
    """Find non-dominated designs from evaluation results.

    Objectives:
    - Minimize panel area.
    - Maximize average shadow area.

    If two designs have identical objective values,
    only the first one is retained.
    """
    pareto_front = []

    for candidate in results:
        is_dominated = False

        for other in results:
            if candidate is other:
                continue

            area_is_better_or_equal = (
                other["panel_area"] <= candidate["panel_area"]
            )

            shadow_is_better_or_equal = (
                other["average_shadow_area"]
                >= candidate["average_shadow_area"]
            )

            strictly_better = (
                other["panel_area"] < candidate["panel_area"]
                or other["average_shadow_area"]
                > candidate["average_shadow_area"]
            )

            if (
                area_is_better_or_equal
                and shadow_is_better_or_equal
                and strictly_better
            ):
                is_dominated = True
                break

        if not is_dominated:
            duplicate = any(
                item["panel_area"] == candidate["panel_area"]
                and item["average_shadow_area"]
                == candidate["average_shadow_area"]
                for item in pareto_front
            )

            if not duplicate:
                pareto_front.append(candidate)

    return pareto_front

def run_optimization(width_values, depth_values, evaluate_design):
    """Run grid search and extract the Pareto Front.

    Returns
    -------
    dict
        all_results: all evaluated designs
        pareto_front: non-dominated designs
    """

    # Step 1: Evaluate all design combinations
    all_results = run_grid_search(
        width_values,
        depth_values,
        evaluate_design,
    )

    # Step 2: Find non-dominated designs
    pareto_front = find_pareto_front(all_results)

    # Step 3: Return both results
    return {
        "all_results": all_results,
        "pareto_front": pareto_front,
    }
