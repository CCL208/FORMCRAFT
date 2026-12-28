
import math

import pytest

from my_tool.shading import (
    calculate_average_shaded_area,
    calculate_shaded_area,
    project_panel_shadow,
    analyze_shading_over_time,
    create_shading_evaluator,
)


def test_panel_projects_shadow_onto_facade():
    area = calculate_shaded_area(
        sun_vector=(0.0, -math.sqrt(0.5), math.sqrt(0.5)),
        facade_width=4.0,
        facade_height=3.0,
        panel_width=4.0,
        panel_depth=1.0,
    )

    assert area == pytest.approx(4.0)


def test_shadow_area_increases_with_panel_depth():
    sun = (0.0, -math.sqrt(0.5), math.sqrt(0.5))

    shallow_area = calculate_shaded_area(
        sun, 4.0, 3.0, 4.0, 1.0
    )
    deep_area = calculate_shaded_area(
        sun, 4.0, 3.0, 4.0, 2.0
    )

    assert deep_area > shallow_area
    assert deep_area == pytest.approx(8.0)


def test_shadow_is_clipped_to_facade_width():
    area = calculate_shaded_area(
        sun_vector=(0.0, -math.sqrt(0.5), math.sqrt(0.5)),
        facade_width=4.0,
        facade_height=3.0,
        panel_width=2.0,
        panel_depth=1.0,
        panel_center_x=0.0,
    )

    # Half of the projected shadow lies outside the facade.
    assert area == pytest.approx(1.0)


def test_sun_on_wrong_side_returns_no_shadow():
    area = calculate_shaded_area(
        sun_vector=(0.0, 1.0, 1.0),
        facade_width=4.0,
        facade_height=3.0,
        panel_width=4.0,
        panel_depth=1.0,
    )

    assert area == 0.0


def test_sun_below_horizon_returns_no_shadow():
    area = calculate_shaded_area(
        sun_vector=(0.0, -1.0, -0.2),
        facade_width=4.0,
        facade_height=3.0,
        panel_width=4.0,
        panel_depth=1.0,
    )

    assert area == 0.0


def test_projected_polygon_stays_inside_facade():
    polygon = project_panel_shadow(
        sun_vector=(0.0, -math.sqrt(0.5), math.sqrt(0.5)),
        facade_width=4.0,
        facade_height=3.0,
        panel_width=4.0,
        panel_depth=2.0,
    )

    assert len(polygon) >= 3

    for x, z in polygon:
        assert 0.0 <= x <= 4.0
        assert 0.0 <= z <= 3.0


def test_invalid_dimensions_raise_value_error():
    with pytest.raises(ValueError):
        calculate_shaded_area(
            sun_vector=(0.0, -1.0, 1.0),
            facade_width=0.0,
            facade_height=3.0,
            panel_width=4.0,
            panel_depth=1.0,
        )


def test_invalid_sun_vector_raises_value_error():
    with pytest.raises(ValueError):
        calculate_shaded_area(
            sun_vector=(0.0, -1.0),
            facade_width=4.0,
            facade_height=3.0,
            panel_width=4.0,
            panel_depth=1.0,
        )


def test_average_shaded_area():
    sun_vectors = [
        (0.0, -math.sqrt(0.5), math.sqrt(0.5)),
        (0.0, -math.sqrt(0.5), math.sqrt(0.5)),
        (0.0, 1.0, 1.0),
    ]

    average_area = calculate_average_shaded_area(
        sun_vectors=sun_vectors,
        facade_width=4.0,
        facade_height=3.0,
        panel_width=4.0,
        panel_depth=1.0,
    )

    assert average_area == pytest.approx(8.0 / 3.0)


def test_average_shaded_area_with_empty_vectors():
    with pytest.raises(ValueError):
        calculate_average_shaded_area(
            sun_vectors=[],
            facade_width=4.0,
            facade_height=3.0,
            panel_width=4.0,
            panel_depth=1.0,
        )


def test_average_shaded_area_with_no_sunlight():
    sun_vectors = [
        (0.0, 1.0, 1.0),
        (0.0, 1.0, 1.0),
    ]

    average_area = calculate_average_shaded_area(
        sun_vectors=sun_vectors,
        facade_width=4.0,
        facade_height=3.0,
        panel_width=4.0,
        panel_depth=1.0,
    )

    assert average_area == 0.0


def test_analyze_shading_over_time():
    result = analyze_shading_over_time(
        latitude=25.0330,
        longitude=121.5654,
        date_value="2026-06-21",
        start_time="08:00",
        end_time="17:00",
        interval_minutes=60,
        facade_width=4,
        facade_height=3,
        panel_width=4,
        panel_depth=1,
    )

    assert result["sample_count"] == 10
    assert len(result["samples"]) == 10
    assert result["average_shaded_area"] >= 0
    assert result["average_shaded_area"] <= 12


def test_analyze_shading_over_time_invalid_interval():
    with pytest.raises(ValueError):
        analyze_shading_over_time(
            latitude=25.0330,
            longitude=121.5654,
            date_value="2026-06-21",
            start_time="08:00",
            end_time="17:00",
            interval_minutes=0,
            facade_width=4,
            facade_height=3,
            panel_width=4,
            panel_depth=1,
        )


def test_analyze_shading_over_time_invalid_time_range():
    with pytest.raises(ValueError):
        analyze_shading_over_time(
            latitude=25.0330,
            longitude=121.5654,
            date_value="2026-06-21",
            start_time="17:00",
            end_time="08:00",
            interval_minutes=60,
            facade_width=4,
            facade_height=3,
            panel_width=4,
            panel_depth=1,
        )


def test_create_shading_evaluator():
    evaluate_design = create_shading_evaluator(
        latitude=25.0330,
        longitude=121.5654,
        date_value="2026-06-21",
        start_time="08:00",
        end_time="17:00",
        interval_minutes=60,
        facade_width=4,
        facade_height=3,
    )

    result = evaluate_design(4, 1)

    assert isinstance(result, float)
    assert math.isfinite(result)
    assert result >= 0
    assert result <= 12
