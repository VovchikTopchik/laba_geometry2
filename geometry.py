import math
from dataclasses import dataclass
from typing import List, Optional, Tuple


Matrix4 = List[List[float]]
Vector4 = List[float]
ScreenPoint = Tuple[int, int]


@dataclass
class Vertex:
    """Вершина меша: координаты и нормаль."""
    position: Tuple[float, float, float]
    normal: Tuple[float, float, float] = (0.0, 0.0, 0.0)


@dataclass
class Mesh:
    """Индексированный меш: общий список вершин и треугольников."""
    vertices: List[Vertex]
    triangles: List[Tuple[int, int, int]]


def multiply_matrices(matrix_a: Matrix4, matrix_b: Matrix4) -> Matrix4:
    result = [[0.0 for _ in range(4)] for _ in range(4)]
    for row in range(4):
        for column in range(4):
            for index in range(4):
                result[row][column] += (
                    matrix_a[row][index] * matrix_b[index][column]
                )
    return result


def multiply_matrix_vector(matrix: Matrix4, vector: Vector4) -> Vector4:
    result = [0.0, 0.0, 0.0, 0.0]
    for row in range(4):
        for column in range(4):
            result[row] += matrix[row][column] * vector[column]
    return result


def create_rotation_y_matrix(angle: float) -> Matrix4:
    cosine = math.cos(angle)
    sine = math.sin(angle)
    return [
        [cosine, 0.0, sine, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [-sine, 0.0, cosine, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def create_view_matrix(camera_position: Tuple[float, float, float]) -> Matrix4:
    camera_x, camera_y, camera_z = camera_position
    return [
        [1.0, 0.0, 0.0, -camera_x],
        [0.0, 1.0, 0.0, -camera_y],
        [0.0, 0.0, 1.0, -camera_z],
        [0.0, 0.0, 0.0, 1.0],
    ]


def create_perspective_matrix(
    field_of_view: float,
    aspect_ratio: float,
    near_plane: float,
    far_plane: float,
) -> Matrix4:
    scale = 1.0 / math.tan(field_of_view / 2.0)
    return [
        [scale / aspect_ratio, 0.0, 0.0, 0.0],
        [0.0, scale, 0.0, 0.0],
        [
            0.0,
            0.0,
            (far_plane + near_plane) / (near_plane - far_plane),
            (2.0 * far_plane * near_plane) / (near_plane - far_plane),
        ],
        [0.0, 0.0, -1.0, 0.0],
    ]


# ------------------------------- Создание куба -----------------------------

def create_cube(size: float) -> Mesh:
    half = size / 2.0
    vertices = [
        Vertex((-half, -half, -half)),
        Vertex(( half, -half, -half)),
        Vertex(( half,  half, -half)),
        Vertex((-half,  half, -half)),
        Vertex((-half, -half,  half)),
        Vertex(( half, -half,  half)),
        Vertex(( half,  half,  half)),
        Vertex((-half,  half,  half)),
    ]
    triangles = [
        (0, 1, 2), (0, 2, 3),
        (4, 6, 5), (4, 7, 6),
        (0, 4, 5), (0, 5, 1),
        (3, 2, 6), (3, 6, 7),
        (0, 3, 7), (0, 7, 4),
        (1, 5, 6), (1, 6, 2),
    ]
    return Mesh(vertices, triangles)


def get_mesh_edges(mesh: Mesh) -> List[Tuple[int, int]]:
    edges = set()
    for triangle in mesh.triangles:
        first, second, third = triangle
        for start, end in (
            (first, second),
            (second, third),
            (third, first),
        ):
            edges.add((min(start, end), max(start, end)))
    return sorted(edges)


# ------------------------ Конвейер преобразований --------------------------

def project_vertex(
    vertex: Vertex,
    mvp_matrix: Matrix4,
    screen_width: int,
    screen_height: int,
) -> Optional[ScreenPoint]:
    """
    Преобразует вершину в экранную точку.
    Размеры экрана передаются явно — модуль не зависит от глобальных констант.
    """
    x, y, z = vertex.position
    clip_position = multiply_matrix_vector(mvp_matrix, [x, y, z, 1.0])
    clip_x, clip_y, _clip_z, clip_w = clip_position

    if clip_w <= 0.0:
        return None

    normalized_x = clip_x / clip_w
    normalized_y = clip_y / clip_w

    screen_x = int((normalized_x + 1.0) * 0.5 * screen_width)
    screen_y = int((1.0 - normalized_y) * 0.5 * screen_height)

    return screen_x, screen_y


def transform_mesh(
    mesh: Mesh,
    model_matrix: Matrix4,
    view_matrix: Matrix4,
    projection_matrix: Matrix4,
    screen_width: int,
    screen_height: int,
) -> List[Optional[ScreenPoint]]:
    """Преобразует все вершины меша по цепочке Projection * View * Model."""
    view_model_matrix = multiply_matrices(view_matrix, model_matrix)
    mvp_matrix = multiply_matrices(projection_matrix, view_model_matrix)

    projected_vertices = []
    for vertex in mesh.vertices:
        projected_vertices.append(
            project_vertex(vertex, mvp_matrix, screen_width, screen_height)
        )
    return projected_vertices
