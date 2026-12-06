"""Search for a target in a strictly bitonic (mountain) array.

A bitonic array increases and then decreases. Either side may be empty, so a
fully increasing or fully decreasing array is also supported. Values are
distinct, as in the interview prompt.

Examples:
    [1, 2, 3, 5, 7, 9, 11, 6, 0], target=9 -> 5
    [1, 2, 4, 11, 7, 6, 0], target=8 -> -1
"""


def find_peak(nums):
    """Return the index of the maximum in O(log n), or -1 for an empty list."""
    if not nums:
        return -1

    low, high = 0, len(nums) - 1
    while low < high:
        mid = (low + high) // 2
        if nums[mid] < nums[mid + 1]:
            low = mid + 1
        else:
            high = mid
    return low


def binary_search(nums, target, low, high, descending=False):
    """Search a sorted inclusive range and return its index, or -1."""
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            return mid

        is_before = nums[mid] > target if descending else nums[mid] < target
        if is_before:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def find_elem(nums, target):
    """Return the target's index in a bitonic array, or -1 if absent.

    Time: O(log n). Extra space: O(1).
    """
    if not nums:
        return -1

    peak = find_peak(nums)
    index = binary_search(nums, target, 0, peak)
    if index != -1:
        return index
    return binary_search(nums, target, peak + 1, len(nums) - 1, descending=True)


