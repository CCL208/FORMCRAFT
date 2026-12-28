from my_tool.shading import create_shading_evaluator
from my_tool.optimization import run_optimization


def test_shading_and_optimization_integration():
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

    results = run_optimization(
        width_values=[2, 3],
        depth_values=[0.5, 1.0],
        evaluate_design=evaluate_design,
    )

    all_results = results["all_results"]
    pareto_front = results["pareto_front"]

    assert len(all_results) == 4
    assert len(pareto_front) > 0

    for item in all_results:
        assert item["panel_area"] > 0
        assert item["average_shadow_area"] >= 0

    pareto_dimensions = {
        (item["width"], item["depth"])
        for item in pareto_front
    }

    assert (2, 1.0) not in pareto_dimensions
    assert (3, 0.5) in pareto_dimensions
