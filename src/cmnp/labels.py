"""Minimal text-label repulsion (no extra dependency)."""
import numpy as np


def repel(ax, texts, iterations=250, step=0.004):
    """Nudges overlapping matplotlib Text objects apart (in axes-fraction units)."""
    fig = ax.figure
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    xr = np.diff(ax.get_xlim())[0]
    yr = np.diff(ax.get_ylim())[0]
    for _ in range(iterations):
        boxes = [t.get_window_extent(r).expanded(1.03, 1.12) for t in texts]
        moved = False
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                if boxes[i].overlaps(boxes[j]):
                    moved = True
                    xi, yi = texts[i].get_position(); xj, yj = texts[j].get_position()
                    dy = step * yr * (1 if yi >= yj else -1)
                    dx = step * xr * 0.5 * (1 if xi >= xj else -1)
                    texts[i].set_position((xi + dx, yi + dy)); texts[j].set_position((xj - dx, yj - dy))
        if not moved:
            break
