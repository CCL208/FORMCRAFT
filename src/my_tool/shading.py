
"""Geometric shading analysis for a rectangular facade and overhang."""

from math import isfinite
from typing import List, Sequence, Tuple
from datetime import datetime, timedelta

from my_tool.solar import calculate_sun_position

Point2D = Tuple[float, float]


def _validate_positive(name: str, value: float) -> None:
    if not isfinite(value) or value <= 0:
        raise ValueError("{} must be a finite positive number.".format(name))


def _clip_polygon(
    polygon: List[Point2D],
    axis: int,
    boundary: float,
    keep_greater: bool,
) -> List[Point2D]:
    """Clip a polygon against one axis-aligned boundary."""

    if not polygon:
        return []

    result = []

    def inside(point):
        value = point[axis]
        if keep_greater:
            return value >= boundary
        return value <= boundary

    previous = polygon[-1]
    previous_inside = inside(previous)

    for current in polygon:
        current_inside = inside(current)

        if current_inside != previous_inside:
            denominator = current[axis] - previous[axis]

            if abs(denominator) > 1e-12:
                t = (boundary - previous[axis]) / denominator
                intersection = (
                    previous[0] + t * (current[0] - previous[0]),
                    previous[1] + t * (current[1] - previous[1]),
                )
                result.append(intersection)

        if current_inside:
            result.append(current)

        previous = current
        previous_inside = current_inside

    return result


def _clip_to_facade(
    polygon: List[Point2D],
    facade_width: float,
    facade_height: float,
) -> List[Point2D]:
    """Clip a projected shadow polygon to the facade rectangle."""

    polygon = _clip_polygon(polygon, 0, 0.0, True)
    polygon = _clip_polygon(polygon, 0, facade_width, False)
    polygon = _clip_polygon(polygon, 1, 0.0, True)
    polygon = _clip_polygon(polygon, 1, facade_height, False)

    return polygon


def _polygon_area(polygon: Sequence[Point2D]) -> float:
    """Calculate polygon area using the shoelace formula."""

    if len(polygon) < 3:
        return 0.0

    total = 0.0

    for index, point in enumerate(polygon):
        next_point = polygon[(index + 1) % len(polygon)]
        total += (
            point[0] * next_point[1]
            - next_point[0] * point[1]
        )

    return abs(total) * 0.5


def project_panel_shadow(
    sun_vector: Sequence[float],
    facade_width: float,
    facade_height: float,
    panel_width: float,
    panel_depth: float,
    panel_center_x: float = None,
    panel_z: float = None,
) -> List[Point2D]:
    """Project a horizontal rectangular panel onto a vertical facade.

    Coordinates:
        Facade: Y = 0, X = [0, facade_width], Z = [0, facade_height]
        Panel: horizontal rectangle extending from Y = 0 to Y = -panel_depth

    sun_vector points from the observer toward the sun.
    Incoming light therefore travels in direction -sun_vector.

    Returns:
        The projected shadow polygon clipped to the facade, as (x, z) points.
        Returns an empty list when the sun is on the wrong side or below horizon.
    """

    _validate_positive("facade_width", facade_width)
    _validate_positive("facade_height", facade_height)
    _validate_positive("panel_width", panel_width)
    _validate_positive("panel_depth", panel_depth)

    if len(sun_vector) != 3:
        raise ValueError("sun_vector must contain exactly three values.")

    sx, sy, sz = (float(value) for value in sun_vector)

    if not all(isfinite(value) for value in (sx, sy, sz)):
        raise ValueError("sun_vector values must be finite.")

    if abs(sx) + abs(sy) + abs(sz) < 1e-12:
        raise ValueError("sun_vector must not be a zero vector.")

    # Sun must be in front of the facade (Y+) and above the horizon.
    # Sun must be in front of the south-facing facade (Y-) and above the horizon.
    if sy >= -1e-12 or sz <= 1e-12:
        return []

    if panel_center_x is None:
        panel_center_x = facade_width * 0.5

    if panel_z is None:
        panel_z = facade_height

    if not isfinite(panel_center_x):
        raise ValueError("panel_center_x must be finite.")

    if not isfinite(panel_z) or not 0 <= panel_z <= facade_height:
        raise ValueError("panel_z must be within the facade height.")

    x_min = panel_center_x - panel_width * 0.5
    x_max = panel_center_x + panel_width * 0.5

    # Panel corners, ordered around the horizontal rectangle.
    panel_corners = [
        (x_min, 0.0),
        (x_max, 0.0),
        (x_max, -panel_depth),
        (x_min, -panel_depth),
    ]

    projected = []

    for x, y in panel_corners:
        # Incoming ray is -sun_vector.
        # Its intersection with Y=0 occurs at t = y / sy.
        projected_x = x - y * sx / sy
        projected_z = panel_z - y * sz / sy

        projected.append((projected_x, projected_z))

    return _clip_to_facade(
        projected,
        facade_width,
        facade_height,
    )


def calculate_shaded_area(
    sun_vector: Sequence[float],
    facade_width: float,
    facade_height: float,
    panel_width: float,
    panel_depth: float,
    panel_center_x: float = None,
    panel_z: float = None,
) -> float:
    """Calculate the facade area shaded by a horizontal rectangular panel."""

    shadow_polygon = project_panel_shadow(
        sun_vector=sun_vector,
        facade_width=facade_width,
        facade_height=facade_height,
        panel_width=panel_width,
        panel_depth=panel_depth,
        panel_center_x=panel_center_x,
        panel_z=panel_z,
    )

    return _polygon_area(shadow_polygon)


def calculate_average_shaded_area(
    sun_vectors: Sequence[Sequence[float]],
    facade_width: float,
    facade_height: float,
    panel_width: float,
    panel_depth: float,
    panel_center_x: float = None,
    panel_z: float = None,
) -> float:
    """Calculate average shaded area across multiple sun positions."""

    if not sun_vectors:
        raise ValueError("sun_vectors must contain at least one vector.")

    total_area = 0.0

    for sun_vector in sun_vectors:
        area = calculate_shaded_area(
            sun_vector=sun_vector,
            facade_width=facade_width,
            facade_height=facade_height,
            panel_width=panel_width,
            panel_depth=panel_depth,
            panel_center_x=panel_center_x,
            panel_z=panel_z,
        )
        total_area += area

    return total_area / len(sun_vectors)


def analyze_shading_over_time(
    latitude: float,
    longitude: float,
    date_value: str,
    start_time: str,
    end_time: str,
    interval_minutes: int,
    facade_width: float,
    facade_height: float,
    panel_width: float,
    panel_depth: float,
    timezone_name: str = "Asia/Taipei",
    panel_center_x: float = None,
    panel_z: float = None,
) -> dict:
    """Analyze average facade shading over a specified time range."""

    if not isinstance(interval_minutes, int) or interval_minutes <= 0:
        raise ValueError("interval_minutes must be a positive integer.")

    try:
        start = datetime.strptime(
            "{} {}".format(date_value, start_time),
            "%Y-%m-%d %H:%M",
        )
        end = datetime.strptime(
            "{} {}".format(date_value, end_time),
            "%Y-%m-%d %H:%M",
        )
    except ValueError as exc:
        raise ValueError(
            "Use date YYYY-MM-DD and times HH:MM."
        ) from exc

    if end < start:
        raise ValueError("end_time must not be earlier than start_time.")

    from my_tool.solar import _get_timezone

    timezone = _get_timezone(timezone_name)
    current = start.replace(tzinfo=timezone)
    end = end.replace(tzinfo=timezone)

    samples = []

    while current <= end:
        solar = calculate_sun_position(
            latitude=latitude,
            longitude=longitude,
            when=current,
        )

        area = calculate_shaded_area(
            sun_vector=solar["sun_vector"],
            facade_width=facade_width,
            facade_height=facade_height,
            panel_width=panel_width,
            panel_depth=panel_depth,
            panel_center_x=panel_center_x,
            panel_z=panel_z,
        )

        samples.append({
            "timestamp": solar["timestamp"],
            "altitude": solar["altitude"],
            "azimuth": solar["azimuth"],
            "sun_vector": solar["sun_vector"],
            "is_daylight": solar["is_daylight"],
            "shaded_area": area,
        })

        current += timedelta(minutes=interval_minutes)

    average_area = sum(
        sample["shaded_area"] for sample in samples
    ) / len(samples)

    return {
        "average_shaded_area": average_area,
        "sample_count": len(samples),
        "samples": samples,
    }


def create_shading_evaluator(
    latitude,
    longitude,
    date_value,
    start_time,
    end_time,
    interval_minutes,
    facade_width,
    facade_height,
):
    """Create an evaluator for different panel dimensions.

    The returned function accepts panel width and depth,
    and returns the average shaded facade area in square meters.
    """

    def evaluate_design(width, depth):
        result = analyze_shading_over_time(
            latitude=latitude,
            longitude=longitude,
            date_value=date_value,
            start_time=start_time,
            end_time=end_time,
            interval_minutes=interval_minutes,
            facade_width=facade_width,
            facade_height=facade_height,
            panel_width=width,
            panel_depth=depth,
        )

        return result["average_shaded_area"]

    return evaluate_design
