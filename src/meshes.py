from math import pi, sin, cos
from panda3d.core import (
    GeomVertexFormat, GeomVertexData, GeomVertexWriter,
    Geom, GeomTriangles, GeomNode, NodePath,
)

CUBE_CORNERS = [
    (-0.5, -0.5, -0.5), (0.5, -0.5, -0.5), (0.5, 0.5, -0.5), (-0.5, 0.5, -0.5),
    (-0.5, -0.5, 0.5), (0.5, -0.5, 0.5), (0.5, 0.5, 0.5), (-0.5, 0.5, 0.5),
]
CUBE_FACES = [
    (0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0),
    (3, 2, 6, 7), (4, 0, 3, 7), (1, 5, 6, 2),
]


def _vertex_format():
    return GeomVertexFormat.getV3c4()


def _build_mesh(name, positions, indices, parent):
    vdata = GeomVertexData(name, _vertex_format(), Geom.UHStatic)
    vdata.setNumRows(len(positions))
    vertex = GeomVertexWriter(vdata, "vertex")
    color = GeomVertexWriter(vdata, "color")
    for px, py, pz in positions:
        vertex.addData3(px, py, pz)
    for _ in positions:
        color.addData4(1.0, 1.0, 1.0, 1.0)
    tris = GeomTriangles(Geom.UHStatic)
    for a, b, c in indices:
        tris.addVertices(a, b, c)
    geom = Geom(vdata)
    geom.addPrimitive(tris)
    node = GeomNode(name)
    node.addGeom(geom)
    mesh = NodePath(node)
    mesh.reparentTo(parent)
    mesh.setTwoSided(True)
    return mesh


def make_box(parent, name, sx, sy, sz):
    positions = []
    indices = []
    for face in CUBE_FACES:
        base = len(positions)
        for corner in face:
            positions.append(CUBE_CORNERS[corner])
        indices.append((base, base + 1, base + 2))
        indices.append((base, base + 2, base + 3))
    mesh = _build_mesh(name, positions, indices, parent)
    mesh.setScale(sx, sy, sz)
    return mesh


def make_sphere(parent, name, radius, rings=8, segments=12):
    positions = []
    indices = []
    for i in range(rings + 1):
        phi = pi * i / rings
        for j in range(segments):
            theta = 2.0 * pi * j / segments
            positions.append((
                radius * sin(phi) * cos(theta),
                radius * sin(phi) * sin(theta),
                radius * cos(phi),
            ))
    for i in range(rings):
        for j in range(segments):
            a = i * segments + j
            b = i * segments + (j + 1) % segments
            c = (i + 1) * segments + j
            d = (i + 1) * segments + (j + 1) % segments
            indices.append((a, c, b))
            indices.append((b, c, d))
    return _build_mesh(name, positions, indices, parent)
