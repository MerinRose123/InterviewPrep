"""Find a horizontal line that divides non-overlapping square cakes by area.

Each cake is (x, y, side), with (x, y) its lower-left corner. The x position
does not affect a horizontal cut. Binary search works because the total area
below the cut is a non-decreasing function of its y coordinate.

Time: O(n log((max_y - min_y) / epsilon)); extra space: O(1).
"""


def horizontal_partition(cakes, epsilon=1e-7):
    if not cakes:
        raise ValueError("at least one cake is required")
    if any(side < 0 for _, _, side in cakes):
        raise ValueError("cake side lengths must be non-negative")

    total_area = sum(side * side for _, _, side in cakes)
    if total_area == 0:
        return min(y for _, y, _ in cakes)
    half_area = total_area / 2

    low = min(y for _, y, _ in cakes)
    high = max(y + side for _, y, side in cakes)
    while high - low > epsilon:
        mid = (low + high) / 2
        area_below = sum(
            side * max(0.0, min(mid - y, side))
            for _, y, side in cakes
        )
        if area_below < half_area:
            low = mid
        else:
            high = mid
    return (low + high) / 2


