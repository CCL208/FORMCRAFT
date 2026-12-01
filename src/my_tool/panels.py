
"""Panel data extraction from a COMPAS Mesh."""

from compas.datastructures import Mesh


def extract_panels(mesh):
    """Extract geometric properties from every face of a COMPAS Mesh.

    Parameters
    ----------
    mesh : compas.datastructures.Mesh
        The facade mesh. Each face represents one analysis panel.

    Returns
    -------
    list[dict]
        Panel records containing face_key, centroid, normal and area.

    Raises
    ------
    TypeError
        If the input is not a COMPAS Mesh.
    ValueError
        If the mesh contains no faces.
    """
    if not isinstance(mesh, Mesh):
        raise TypeError("mesh must be a COMPAS Mesh")

    face_keys = list(mesh.faces())

    if not face_keys:
        raise ValueError("mesh must contain at least one face")

    panels = []

    for fkey in face_keys:
        centroid = mesh.face_centroid(fkey)
        normal = mesh.face_normal(fkey)
        area = mesh.face_area(fkey)

        panels.append({
            "face_key": fkey,
            "centroid": tuple(float(x) for x in centroid),
            "normal": tuple(float(x) for x in normal),
            "area": float(area),
        })

    return panels
