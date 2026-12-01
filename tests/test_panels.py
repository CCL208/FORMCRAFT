
import pytest

from compas.datastructures import Mesh
from my_tool.panels import extract_panels


def make_single_panel():
    """Create a 1 x 1 m square panel on the XY plane."""
    vertices = [
        [0.0, 0.0, 0.0],
        [1.0, 0.0, 0.0],
        [1.0, 1.0, 0.0],
        [0.0, 1.0, 0.0],
    ]

    faces = [[0, 1, 2, 3]]

    return Mesh.from_vertices_and_faces(vertices, faces)


def test_extract_one_panel():
    mesh = make_single_panel()

    panels = extract_panels(mesh)

    assert len(panels) == 1


def test_panel_centroid():
    mesh = make_single_panel()

    panel = extract_panels(mesh)[0]

    assert panel["centroid"] == pytest.approx((0.5, 0.5, 0.0))


def test_panel_normal():
    mesh = make_single_panel()

    panel = extract_panels(mesh)[0]

    assert panel["normal"] == pytest.approx((0.0, 0.0, 1.0))


def test_panel_area():
    mesh = make_single_panel()

    panel = extract_panels(mesh)[0]

    assert panel["area"] == pytest.approx(1.0)


def test_rejects_non_mesh_input():
    with pytest.raises(TypeError):
        extract_panels("not a mesh")


def test_rejects_empty_mesh():
    mesh = Mesh()

    with pytest.raises(ValueError):
        extract_panels(mesh)
