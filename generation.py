from __future__ import annotations
import cv2
import numpy as np
import random as rd
from enum import Enum
from typing import List, Set, Tuple

WIDTH = 512
HEIGHT = 256
FIGURE_SIZE = 50

FPS = 3
DURATION = 30

BACKGROUND_COLOR = 205


class Shape(Enum):
    SQUARE = 1
    CIRCLE = 2
    TRIANGLE = 3


class Figure():
    def __init__(self, shape: Shape, color: Tuple[int]) -> None:
        self.shape = shape
        self.color = color
        self.dir_x = rd.choice([-1, 1])
        self.dir_y = rd.choice([-1, 1])
        self.init_position()

    def get_x(self):
        return self.x if not self.is_circle() else self.x - FIGURE_SIZE / 2

    def get_y(self):
        return self.y if not self.is_circle() else self.y - FIGURE_SIZE / 2

    def get_next_x(self):
        return self.get_x() + self.dir_x

    def get_next_y(self):
        return self.get_y() + self.dir_y

    def invert_x_dir(self):
        self.dir_x *= -1

    def invert_y_dir(self):
        self.dir_y *= -1

    def init_position(self):
        lower = 0 if not self.is_circle() else FIGURE_SIZE / 2
        self.x = rd.randint(lower, WIDTH - FIGURE_SIZE + 1)
        self.y = rd.randint(lower, HEIGHT - FIGURE_SIZE + 1)

    def update_position(self):
        self.x += self.dir_x
        self.y += self.dir_y

    def is_circle(self):
        return self.shape == Shape.CIRCLE

    def is_overlaping(self, figures: List[Figure], x: int = None, y: int = None) -> bool:
        if len(figures) == 0:
            return False
        if x is None:
            x = self.get_x()
        if y is None:
            y = self.get_y()
        for f in figures:
            if f is self:
                continue
            fx = f.get_x()
            fy = f.get_y()
            if ((x >= fx and x <= fx + FIGURE_SIZE and y >= fy and y <= fy + FIGURE_SIZE)
                or (x + FIGURE_SIZE >= fx and x + FIGURE_SIZE <= fx + FIGURE_SIZE and y >= fy and y <= fy + FIGURE_SIZE)
                or (x >= fx and x <= fx + FIGURE_SIZE and y + FIGURE_SIZE >= fy and y + FIGURE_SIZE <= fy + FIGURE_SIZE)
                    or (x + FIGURE_SIZE >= fx and x + FIGURE_SIZE <= fx + FIGURE_SIZE and y + FIGURE_SIZE >= fy and y + FIGURE_SIZE <= fy + FIGURE_SIZE)):
                return True
        return False

    def draw(self, frame: np.ndarray):
        x = self.x
        y = self.y
        color = self.color
        if self.shape is Shape.CIRCLE:
            cv2.circle(frame, (x, y), FIGURE_SIZE // 2, color, -1)
        elif self.shape is Shape.SQUARE:
            cv2.rectangle(frame, (x, y), (x + FIGURE_SIZE,
                                          y + FIGURE_SIZE), color, -1)
        else:
            edges = np.array([[x + FIGURE_SIZE - FIGURE_SIZE / 2, y],
                              [x, y + FIGURE_SIZE],
                              [x + FIGURE_SIZE, y + FIGURE_SIZE]], np.int32)
            cv2.polylines(frame, [edges], True, color)
            cv2.fillPoly(frame, [edges], color)


class Noise():
    def __init__(self, noise_size: int) -> None:
        self.noise_size = rd.randint(1, noise_size + 1)
        self.color = (rd.randint(0, 256), rd.randint(
            0, 256), rd.randint(0, 256))
        self.update_position()

    def update_position(self):
        self.x = rd.randint(0, WIDTH + 1)
        self.y = rd.randint(0, HEIGHT + 1)

    def draw(self, frame: np.ndarray):
        cv2.circle(frame, (self.x, self.y), self.noise_size//2, self.color, -1)


def rand_color(min_color: Tuple[int], max_color: Tuple[int]) -> Tuple[int]:
    color = []
    min_len = len(min_color)
    max_len = len(max_color)
    for i in range(0, max(min_len, max_len)):
        lower = min_color[i] if i < min_len else 0
        higher = max_color[i] if i < max_len else 256
        color.append(rd.randint(min(lower, higher), max(lower, higher)))
    return tuple(color)


def init_colors(count: int, min_color: Tuple[int], max_color: Tuple[int]):
    colors = set()
    while len(colors) < count:
        colors.add(rand_color(min_color, max_color))
    return colors


def init_figures(colors: Set[Tuple[int]]) -> List[Figure]:
    figures = []
    for color in colors:
        fig = Figure(rd.choice(list(Shape)), color)
        while fig.is_overlaping(figures):
            fig.init_position()
        figures.append(fig)
    return figures


def init_noise(noise_count: int, noise_size: int):
    return [Noise(noise_size) for _ in range(noise_count)]


def generate_video(save_path: str, shape_count: int, min_color: Tuple[int], max_color: Tuple[int], noise_count: int, noise_size: int, noise_delay: int = 1) -> None:
    colors = init_colors(shape_count, min_color, max_color)
    figures = init_figures(colors)
    noise = init_noise(noise_count, noise_size)

    video = cv2.VideoWriter(save_path+'\\out.avi', cv2.VideoWriter_fourcc(
        'R', 'G', 'B', 'A'), FPS, (WIDTH, HEIGHT))

    for i in range(0, DURATION * FPS):
        frame = np.zeros((HEIGHT, WIDTH, 3), np.uint8)
        frame.fill(BACKGROUND_COLOR)

        for n in noise:
            if i > 0 and i % (FPS * noise_delay) == 0:
                n.update_position()
            n.draw(frame)

        for f in figures:
            if f.is_overlaping(figures, f.get_next_x(), f.get_next_y()):
                f.invert_x_dir()
                f.invert_y_dir()
            if (f.get_next_x() < 0 or f.get_next_x() + FIGURE_SIZE > WIDTH):
                f.invert_x_dir()
            if (f.get_next_y() < 0 or f.get_next_y() + FIGURE_SIZE > HEIGHT):
                f.invert_y_dir()
            f.update_position()
            f.draw(frame)

        video.write(frame)

    video.release()
