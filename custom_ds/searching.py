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
    low = 0
    high = len(data) - 1

    while low <= high:
        mid = (low + high) // 2
        mid_val = key(data[mid])

        if mid_val == target:
            return mid
        elif mid_val < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1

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
    for i, item in enumerate(data):
        if key(item) == target:
            return i
    return -1
