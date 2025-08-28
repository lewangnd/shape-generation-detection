from __future__ import annotations
import cv2
import numpy as np
from collections import defaultdict
from typing import Set, Tuple
from PyQt5.QtWidgets import QMessageBox


class Box():
    def __init__(self, label: str, pos: Tuple[int], color: Tuple[int]) -> None:
        self.label = label
        self.pos = pos
        self.color = color

    def draw(self, frame: np.ndarray):
        pad = 2
        color = (59, 120, 55)
        start_pos = (self.pos[0]-pad, self.pos[1]-pad)
        text_y = start_pos[1]-pad*2
        cv2.putText(frame, self.__str__(), (start_pos[0], text_y),
                    cv2.FONT_HERSHEY_SIMPLEX, .3, color, 1, cv2.LINE_AA)
        cv2.putText(frame, "x:%d, y:%d" % self.pos, (start_pos[0], text_y-13),
                    cv2.FONT_HERSHEY_SIMPLEX, .3, color, 1, cv2.LINE_AA)
        cv2.rectangle(
            frame, (start_pos), (self.pos[0]+FIGURE_SIZE+pad, self.pos[1]+FIGURE_SIZE+pad), color, 1)

    def __str__(self) -> str:
        return '%s %s' % (self.label, str(self.color))


def get_points(x: int, y: int, padding: int):
    pts = set()
    for i in range(x, x + padding + 1):
        for j in range(y, y + padding + 1):
            pts.add((i, j))
    return pts


def is_out_of_bounds(frame: np.ndarray, i: int, j: int):
    return i >= frame.shape[0] or j >= frame.shape[1]


def is_color(frame: np.ndarray, i: int, j: int):
    return not is_out_of_bounds(frame, i, j) and BACKGROUND_COLOR != tuple(frame[i, j])


def is_empty(frame: np.ndarray, i: int, j: int):
    return not is_out_of_bounds(frame, i, j) and BACKGROUND_COLOR == tuple(frame[i, j])


def get_figure_size(frame: np.ndarray, i: int, j: int):
    k = i
    while is_color(frame, k, j):
        k = k + 1
    return k - i - 1


def get_background_color(frame: np.ndarray):
    fd = defaultdict(int)
    first_line = [tuple(c) for c in frame[0, :]]
    last_line = [tuple(c) for c in frame[frame.shape[0]-1, :]]
    for i in range(len(first_line)):
        fd[first_line[i]] += 1
        fd[last_line[i]] += 1
    first_column = [tuple(c) for c in frame[:, 0]]
    last_column = [tuple(c) for c in frame[:, frame.shape[1]-1]]
    for i in range(len(first_column)):
        fd[first_column[i]] += 1
        fd[last_column[i]] += 1
    return max(fd.items(), key=lambda x: x[1])[0]


def get_noise_area(frame: np.ndarray, i: int, j: int) -> Set[Tuple[int]] | None:
    size = get_figure_size(frame, i, j)
    if size > 10:
        return None
    return get_points(i, j-size//2, size)


def get_triangle_area(frame: np.ndarray, i: int, j: int):
    pad = FIGURE_SIZE//2
    if (is_color(frame, i+FIGURE_SIZE, j-pad)
        and is_color(frame, i+FIGURE_SIZE, j+pad)
            and (is_empty(frame, i, j-pad)
                 or is_empty(frame, i, j+pad))):
        return get_points(i, j-pad, FIGURE_SIZE)
    return None


def get_square_area(frame: np.ndarray, i: int, j: int):
    if (is_color(frame, i, j+FIGURE_SIZE)
        and is_color(frame, i+FIGURE_SIZE, j)
            and is_color(frame, i+FIGURE_SIZE, j+FIGURE_SIZE)):
        return get_points(i, j, FIGURE_SIZE)
    return None


def get_circle_area(frame: np.ndarray, i: int, j: int):
    pad = FIGURE_SIZE//2
    if (is_color(frame, i+pad, j-pad)
        and is_color(frame, i+pad, j+pad)
        and is_color(frame, i+FIGURE_SIZE, j)
            and (is_empty(frame, i, j-pad)
                 or is_empty(frame, i, j+pad)
                 or is_empty(frame, i+FIGURE_SIZE, j-pad)
                 or is_empty(frame, i+FIGURE_SIZE, j+pad))):
        return get_points(i, j-pad, FIGURE_SIZE)
    return None


def detect_figures(video_uri: str) -> None:
    global FIGURE_SIZE, BACKGROUND_COLOR
    FIGURE_SIZE = None
    BACKGROUND_COLOR = None

    video = cv2.VideoCapture(video_uri)
    if not video.isOpened():
        alert = QMessageBox()
        alert.setText("Erreur lors de l'ouverture du fichier vidéo.")
        alert.exec()
        return

    fps = int(video.get(cv2.CAP_PROP_FPS))

    while video.isOpened():
        ret, frame = video.read()
        if ret:
            if BACKGROUND_COLOR == None:
                BACKGROUND_COLOR = get_background_color(frame)
            seen = set()
            bounding_boxes = []
            height, width, _ = frame.shape
            for i in range(0, height):
                for j in range(0, width):
                    if (i, j) in seen or is_empty(frame, i, j):
                        continue
                    pts = get_noise_area(frame, i, j)
                    if pts:
                        seen.update(pts)
                    else:
                        if not FIGURE_SIZE:
                            FIGURE_SIZE = get_figure_size(frame, i, j)
                        pts = get_triangle_area(frame, i, j)
                        if pts:
                            seen.update(pts)
                            bounding_boxes.append(
                                Box("triangle", (j-FIGURE_SIZE//2, i), tuple(frame[i, j])))
                            continue
                        pts = get_square_area(frame, i, j)
                        if pts:
                            seen.update(pts)
                            bounding_boxes.append(
                                Box("square", (j, i), tuple(frame[i, j])))
                            continue
                        pts = get_circle_area(frame, i, j)
                        if pts:
                            seen.update(pts)
                            bounding_boxes.append(
                                Box("circle", (j-FIGURE_SIZE//2, i), tuple(frame[i, j])))
                            continue

            for box in bounding_boxes:
                box.draw(frame)

            cv2.imshow('Appuyer sur Q pour fermer', frame)

            if cv2.waitKey(1000//fps) & 0xFF == ord('q'):
                break
        else:
            break

    video.release()
    cv2.destroyAllWindows()
