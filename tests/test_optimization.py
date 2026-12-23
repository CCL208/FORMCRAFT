
import pytest

from my_tool.optimization import (
    calculate_panel_area,
    run_grid_search,
    find_pareto_front,
    run_optimization,
)

def test_calculate_panel_area():
    assert calculate_panel_area(2.0, 0.6) == 1.2


def test_calculate_panel_area_square():
    assert calculate_panel_area(2.0, 2.0) == 4.0


def test_calculate_panel_area_rejects_zero():
    with pytest.raises(ValueError):
        calculate_panel_area(0, 2.0)


def test_calculate_panel_area_rejects_negative():
    with pytest.raises(ValueError):
        calculate_panel_area(2.0, -0.5)


def test_calculate_panel_area_rejects_infinity():
    with pytest.raises(ValueError):
        calculate_panel_area(float("inf"), 2.0)


def test_calculate_panel_area_rejects_nan():
    with pytest.raises(ValueError):
        calculate_panel_area(float("nan"), 2.0)




def fake_evaluate_design(width, depth):
    """Simple fake function for testing."""
    return width * 0.4 + depth * 1.5


def test_grid_search_number_of_results():
    results = run_grid_search(
        [1.0, 1.5, 2.0],
        [0.3, 0.6, 0.9],
        fake_evaluate_design,
    )

    assert len(results) == 9


def test_grid_search_combinations():
    results = run_grid_search(
        [1.0, 2.0],
        [0.3, 0.6],
        fake_evaluate_design,
    )

    assert len(results) == 4

    assert results[0]["width"] == 1.0
    assert results[0]["depth"] == 0.3

    assert results[1]["width"] == 1.0
    assert results[1]["depth"] == 0.6

    assert results[2]["width"] == 2.0
    assert results[2]["depth"] == 0.3


def test_grid_search_panel_area():
    results = run_grid_search(
        [2.0],
        [0.6],
        fake_evaluate_design,
    )

    assert results[0]["panel_area"] == 1.2


def test_grid_search_shadow_area():
    results = run_grid_search(
        [2.0],
        [0.6],
        fake_evaluate_design,
    )

    assert results[0]["average_shadow_area"] == 1.7


def test_grid_search_empty_values():
    results = run_grid_search(
        [],
        [0.3, 0.6],
        fake_evaluate_design,
    )

    assert results == []


def test_grid_search_rejects_invalid_evaluator():
    with pytest.raises(ValueError):
        run_grid_search([1.0], [0.3], 123)


def test_grid_search_rejects_negative_shadow_area():
    def invalid_evaluator(width, depth):
        return -1.0

    with pytest.raises(ValueError):
        run_grid_search([1.0], [0.3], invalid_evaluator)


def test_pareto_front_removes_dominated_designs():
    results = [
        {
            "width": 1.0,
            "depth": 1.0,
            "panel_area": 1.0,
            "average_shadow_area": 1.5,
        },
        {
            "width": 2.0,
            "depth": 1.0,
            "panel_area": 2.0,
            "average_shadow_area": 1.2,
        },
        {
            "width": 1.5,
            "depth": 1.0,
            "panel_area": 1.5,
            "average_shadow_area": 2.0,
        },
    ]

    pareto = find_pareto_front(results)

    assert len(pareto) == 2
    assert results[0] in pareto
    assert results[2] in pareto
    assert results[1] not in pareto


def test_pareto_front_keeps_identical_objectives_once():
    results = [
        {
            "width": 1.0,
            "depth": 1.0,
            "panel_area": 1.0,
            "average_shadow_area": 1.5,
        },
        {
            "width": 2.0,
            "depth": 0.5,
            "panel_area": 1.0,
            "average_shadow_area": 1.5,
        },
    ]

    pareto = find_pareto_front(results)

    assert len(pareto) == 1
    assert pareto[0] is results[0]


def test_pareto_front_keeps_all_non_dominated_designs():
    results = [
        {
            "width": 1.0,
            "depth": 1.0,
            "panel_area": 1.0,
            "average_shadow_area": 1.0,
        },
        {
            "width": 2.0,
            "depth": 1.0,
            "panel_area": 2.0,
            "average_shadow_area": 2.0,
        },
        {
            "width": 3.0,
            "depth": 1.0,
            "panel_area": 3.0,
            "average_shadow_area": 3.0,
        },
    ]

    pareto = find_pareto_front(results)

    assert len(pareto) == 3


def test_pareto_front_empty_results():
    assert find_pareto_front([]) == []


def test_pareto_front_keeps_first_duplicate():
    results = [
        {
            "width": 1.0,
            "depth": 1.0,
            "panel_area": 1.0,
            "average_shadow_area": 1.5,
        },
        {
            "width": 1.0,
            "depth": 1.0,
            "panel_area": 1.0,
            "average_shadow_area": 1.5,
        },
    ]

    pareto = find_pareto_front(results)

    assert len(pareto) == 1
    assert pareto[0] is results[0]

def test_grid_search_and_pareto_front_integration():
    width_values = [1.0, 2.0, 3.0]
    depth_values = [0.3, 0.6, 0.9]

    # Step 1: Generate and evaluate all designs
    results = run_grid_search(
        width_values,
        depth_values,
        fake_evaluate_design,
    )

    # Step 2: Extract Pareto Front
    pareto_front = find_pareto_front(results)

    # Step 3: Check the results
    assert len(results) == 9
    assert len(pareto_front) > 0
    assert len(pareto_front) <= len(results)

    # Every Pareto solution should be one of the evaluated designs.
    for design in pareto_front:
        assert design in results

def test_print_optimization_results():
    width_values = [1.0, 2.0, 3.0]
    depth_values = [0.3, 0.6, 0.9]

    results = run_grid_search(
        width_values,
        depth_values,
        fake_evaluate_design,
    )

    pareto_front = find_pareto_front(results)

    print("\nAll Designs:")
    for design in results:
        print(design)

    print("\nPareto Front:")
    for design in pareto_front:
        print(design)

def test_run_optimization():
    width_values = [1.0, 2.0, 3.0]
    depth_values = [0.3, 0.6, 0.9]

    results = run_optimization(
        width_values,
        depth_values,
        fake_evaluate_design,
    )

    # Check returned dictionary
    assert "all_results" in results
    assert "pareto_front" in results

    # Check all evaluated designs
    assert len(results["all_results"]) == 9

    # Check Pareto Front
    assert len(results["pareto_front"]) > 0

    # Every Pareto solution must exist in all results
    for design in results["pareto_front"]:
        assert design in results["all_results"]
