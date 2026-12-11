import math
import os
import time
from typing import List, Optional, Tuple
import pygame

from geometry import (
    ScreenPoint,
    create_cube,
    create_perspective_matrix,
    create_rotation_y_matrix,
    create_view_matrix,
    get_mesh_edges,
    transform_mesh,
)


WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

FPS = 30
FRAME_COUNT = 180
ROTATION_SPEED = 2.0 * math.pi / FRAME_COUNT

CUBE_SIZE = 2.0
CAMERA_POSITION = (0.0, 0.0, 5.0)
FIELD_OF_VIEW = math.radians(60.0)
NEAR_PLANE = 0.1
FAR_PLANE = 100.0

BACKGROUND_COLOR = (0, 0, 0)
EDGE_COLOR = (255, 255, 255)
EDGE_WIDTH = 2

OUTPUT_DIRECTORY = "output_frames"
SAVE_FRAMES = True


def draw_line_bresenham(
    surface: pygame.Surface,
    start: ScreenPoint,
    end: ScreenPoint,
    color: Tuple[int, int, int],
) -> None:
    """Рисует отрезок целочисленным алгоритмом Брезенхэма."""
    x0, y0 = start
    x1, y1 = end

    delta_x = abs(x1 - x0)
    delta_y = abs(y1 - y0)

    step_x = 1 if x0 < x1 else -1
    step_y = 1 if y0 < y1 else -1

    error = delta_x - delta_y

    while True:
        if 0 <= x0 < WINDOW_WIDTH and 0 <= y0 < WINDOW_HEIGHT:
            surface.set_at((x0, y0), color)

        if x0 == x1 and y0 == y1:
            break

        doubled_error = 2 * error

        if doubled_error > -delta_y:
            error -= delta_y
            x0 += step_x

        if doubled_error < delta_x:
            error += delta_x
            y0 += step_y


def draw_wireframe(
    surface: pygame.Surface,
    projected_vertices: List[Optional[ScreenPoint]],
    edges: List[Tuple[int, int]],
) -> None:
    """Рисует все рёбра куба без заполнения граней."""
    for start_index, end_index in edges:
        start_point = projected_vertices[start_index]
        end_point = projected_vertices[end_index]

        if start_point is None or end_point is None:
            continue

        draw_line_bresenham(surface, start_point, end_point, EDGE_COLOR)



pygame.init()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
clock = pygame.time.Clock()

cube = create_cube(CUBE_SIZE)
cube_edges = get_mesh_edges(cube)

view_matrix = create_view_matrix(CAMERA_POSITION)
projection_matrix = create_perspective_matrix(
    FIELD_OF_VIEW,
    WINDOW_WIDTH / WINDOW_HEIGHT,
    NEAR_PLANE,
    FAR_PLANE,
)

if SAVE_FRAMES:
    os.makedirs(OUTPUT_DIRECTORY, exist_ok=True)

font = pygame.font.Font(None, 24)  # создаём шрифт один раз

running = True
frame_number = 0
start_time = time.perf_counter()

while running and frame_number < FRAME_COUNT:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    if not running:
        break

    rotation_angle = frame_number * ROTATION_SPEED
    model_matrix = create_rotation_y_matrix(rotation_angle)

    projected_vertices = transform_mesh(
        cube,
        model_matrix,
        view_matrix,
        projection_matrix,
        WINDOW_WIDTH,
        WINDOW_HEIGHT,
    )

    screen.fill(BACKGROUND_COLOR)
    draw_wireframe(screen, projected_vertices, cube_edges)

    frame_label = font.render(
        f"Кадр: {frame_number + 1}/{FRAME_COUNT}   ESC — выход",
        True,
        (220, 220, 220),
    )
    screen.blit(frame_label, (15, 15))

    pygame.display.flip()

    if SAVE_FRAMES:
        frame_path = os.path.join(
            OUTPUT_DIRECTORY,
            f"frame_{frame_number:04d}.png",
        )
        pygame.image.save(screen, frame_path)

    frame_number += 1
    clock.tick(FPS)

elapsed_time = time.perf_counter() - start_time

print("Рендеринг завершён.")
print(f"Сохранено кадров: {frame_number}")
print(f"Вершин: {len(cube.vertices)}")
print(f"Треугольников: {len(cube.triangles)}")
print(f"Рёбер: {len(cube_edges)}")
print(f"Время работы: {elapsed_time:.2f} сек.")

if SAVE_FRAMES:
    print(f"Кадры находятся в папке: {OUTPUT_DIRECTORY}")

pygame.quit()


