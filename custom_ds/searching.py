def binary_search_with_steps(data, target, key=lambda x: x):
    """Mencari target pada list terurut dengan Binary Search.

    Mengembalikan tuple (indeks, jumlah_langkah); indeks -1 jika tidak ditemukan.
    """
    low = 0
    high = len(data) - 1
    steps = 0

    while low <= high:
        steps += 1
        mid = (low + high) // 2
        mid_val = key(data[mid])

        if mid_val == target:
            return mid, steps
        if mid_val < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1, steps


def binary_search(data, target, key=lambda x: x):
    """Mencari target pada list terurut; mengembalikan indeks atau -1."""
    index, _ = binary_search_with_steps(data, target, key=key)
    return index


def linear_search_with_steps(data, target, key=lambda x: x):
    """Mencari target secara sekuensial dan mengembalikan (indeks, jumlah_langkah)."""
    for i, item in enumerate(data):
        if key(item) == target:
            return i, i + 1
    return -1, len(data)


def linear_search(data, target, key=lambda x: x):
    """Mencari target dengan Linear Search; mengembalikan indeks atau -1."""
    index, _ = linear_search_with_steps(data, target, key=key)
    return index
