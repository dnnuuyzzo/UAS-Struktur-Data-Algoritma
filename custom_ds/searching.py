def binary_search_with_trace(data, target, key=lambda x: x):
    """
    Mencari target dalam list terurut menggunakan Binary Search
    sekaligus mencatat jejak tiap langkah (low, mid, high, nilai, keputusan).

    Input:
      data: list terurut
      target: nilai yang dicari
      key: fungsi lambda untuk mengambil nilai dari elemen list
    Output:
      tuple (index, steps, trace)
    """
    low = 0
    high = len(data) - 1
    steps = 0
    trace = []

    while low <= high:
        steps += 1
        mid = (low + high) // 2
        mid_val = key(data[mid])

        if mid_val == target:
            decision = "Ditemukan"
            status = "found"
            trace.append({
                "step": steps,
                "low": low,
                "mid": mid,
                "high": high,
                "mid_val": mid_val,
                "decision": decision,
                "status": status,
            })
            return mid, steps, trace
        elif mid_val < target:
            decision = f"mid < target → geser low = {mid + 1}"
            status = "right"
            trace.append({
                "step": steps,
                "low": low,
                "mid": mid,
                "high": high,
                "mid_val": mid_val,
                "decision": decision,
                "status": status,
            })
            low = mid + 1
        else:
            decision = f"mid > target → geser high = {mid - 1}"
            status = "left"
            trace.append({
                "step": steps,
                "low": low,
                "mid": mid,
                "high": high,
                "mid_val": mid_val,
                "decision": decision,
                "status": status,
            })
            high = mid - 1

    return -1, steps, trace


def binary_search_with_steps(data, target, key=lambda x: x):
    """
    Mencari target dalam list terurut menggunakan Binary Search
    sekaligus menghitung jumlah langkah (iterasi perbandingan).

    Input:
      data: list terurut
      target: nilai yang dicari
      key: fungsi lambda untuk mengambil nilai dari elemen list
    Output:
      tuple (index, steps):
        - index: indeks elemen jika ditemukan, atau -1 jika tidak ada
        - steps: jumlah iterasi perbandingan yang dilakukan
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
        elif mid_val < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1, steps


def binary_search(data, target, key=lambda x: x):
    """
    Mencari target dalam list terurut menggunakan algoritma Binary Search.
    
    Input:
      data: list terurut
      target: nilai yang dicari
      key: fungsi lambda untuk mengambil nilai dari elemen list
    Output:
      index elemen jika ditemukan, atau -1 jika tidak ada
    Contoh:
      binary_search([1, 3, 4], 3, key=lambda x: x) -> 1
    """
    index, _ = binary_search_with_steps(data, target, key=key)
    return index


def linear_search_with_steps(data, target, key=lambda x: x):
    """
    Mencari target dalam list menggunakan Linear Search
    sekaligus menghitung jumlah langkah (iterasi perbandingan).

    Input:
      data: list data
      target: nilai yang dicari
      key: fungsi lambda untuk mengambil nilai dari elemen list
    Output:
      tuple (index, steps):
        - index: indeks elemen jika ditemukan, atau -1 jika tidak ada
        - steps: jumlah iterasi perbandingan yang dilakukan
    """
    steps = 0
    for i, item in enumerate(data):
        steps += 1
        if key(item) == target:
            return i, steps
    return -1, steps


def linear_search(data, target, key=lambda x: x):
    """
    Mencari target dalam list menggunakan algoritma Linear Search.
    Digunakan untuk perbandingan waktu eksekusi dengan Binary Search.
    
    Input:
      data: list data
      target: nilai yang dicari
      key: fungsi lambda untuk mengambil nilai dari elemen list
    Output:
      index elemen jika ditemukan, atau -1 jika tidak ada
    Contoh:
      linear_search([4, 1, 3], 3, key=lambda x: x) -> 2
    """
    index, _ = linear_search_with_steps(data, target, key=key)
    return index
