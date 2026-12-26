def merge_sort(data, key=lambda x: x, reverse=False):
    """Mengurutkan list secara rekursif menggunakan Merge Sort."""
    if len(data) <= 1:
        return data

    mid = len(data) // 2
    left = merge_sort(data[:mid], key=key, reverse=reverse)
    right = merge_sort(data[mid:], key=key, reverse=reverse)
    return _merge(left, right, key, reverse)


def _merge(left, right, key, reverse):
    """Menggabungkan dua sub-list terurut sesuai urutan yang diminta."""
    result = []
    i = j = 0

    while i < len(left) and j < len(right):
        val_left = key(left[i])
        val_right = key(right[j])
        take_left = val_left >= val_right if reverse else val_left <= val_right

        if take_left:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result
