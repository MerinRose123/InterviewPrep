"""Strict point-in-rectangle check using bottom-left and top-right corners."""


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class Rectangle:
    def __init__(self, bottom_left, top_right):
        x1, y1 = bottom_left
        x2, y2 = top_right
        if x1 > x2 or y1 > y2:
            raise ValueError("bottom_left must not be above or right of top_right")
        self.x1, self.y1 = x1, y1
        self.x2, self.y2 = x2, y2

    def contains(self, point):
        """Return True only when point is strictly inside (edges excluded)."""
        return self.x1 < point.x < self.x2 and self.y1 < point.y < self.y2


