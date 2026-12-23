class ProductBSTNode:
    """Simpul untuk ProductBST."""
    def __init__(self, stock_code, description):
        self.stock_code = stock_code
        self.descriptions = {description}  # Satu StockCode bisa punya beberapa Description
        self.left = None
        self.right = None

class ProductBST:
    """
    Binary Search Tree (BST) untuk pengindeksan produk berdasarkan StockCode (teks).
    
    TODO: 
    - Implementasikan metode insert untuk memasukkan simpul berdasarkan StockCode.
    - Implementasikan metode search untuk pencarian produk efisien.
    - Implementasikan metode inorder untuk traversal terurut.
    - CATATAN KELOMPOK: Pohon harus seimbang (balanced BST) ketika dibangun 
      dari elemen tengah data terurut agar pencarian tetap O(log n).
    """
    def __init__(self):
        self.root = None

    def insert(self, stock_code, description):
        """
        Memasukkan StockCode dan Description ke dalam BST.
        Jika StockCode sudah ada, tambahkan Description ke simpul tersebut.
        
        Input:
          stock_code: str (Kode produk)
          description: str (Nama/deskripsi produk)
        Output:
          None
        Contoh:
          bst.insert("85123A", "WHITE HANGING HEART T-LIGHT HOLDER")
        """
        # TODO: Selesaikan implementasi insert BST
        pass

    def search(self, stock_code):
        """
        Mencari StockCode di dalam BST.
        
        Input:
          stock_code: str (Kode produk yang dicari)
        Output:
          ProductBSTNode jika ditemukan, atau None jika tidak ada.
        Contoh:
          node = bst.search("85123A")
        """
        # TODO: Selesaikan implementasi search BST
        pass

    def inorder(self):
        """
        Melakukan traversal inorder pada BST untuk menghasilkan list simpul terurut.
        
        Input:
          None
        Output:
          list dari ProductBSTNode berurutan berdasarkan StockCode.
        """
        # TODO: Selesaikan implementasi inorder traversal
        pass
