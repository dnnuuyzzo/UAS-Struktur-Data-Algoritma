def merge_sort(data, key=lambda x: x, reverse=False):
    """
    Mengurutkan list menggunakan algoritma Merge Sort secara rekursif.
    Dilarang menggunakan fungsi sort() bawaan Python atau pandas.
    
    Input:
      data: list yang akan diurutkan
      key: fungsi lambda untuk mengambil nilai pembanding
      reverse: boolean (True jika descending, False jika ascending)
    Output:
      list baru yang sudah terurut
    Contoh:
      merge_sort([3, 1, 4], key=lambda x: x) -> [1, 3, 4]
    """
    if len(data) <= 1:
        return data

    mid = len(data) // 2
    left = merge_sort(data[:mid], key=key, reverse=reverse)
    right = merge_sort(data[mid:], key=key, reverse=reverse)

    return _merge(left, right, key=key, reverse=reverse)

def _merge(left, right, key, reverse):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        val_left = key(left[i])
        val_right = key(right[j])
        
        if not reverse:
            condition = val_left <= val_right
        else:
            condition = val_left >= val_right
            
        if condition:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
            
    result.extend(left[i:])
    result.extend(right[j:])
    return result
