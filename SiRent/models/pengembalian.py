class Pengembalian:

    def __init__(self, id_pengembalian, id_pemesanan, tanggal_kembali_aktual,
                 kondisi, denda_terlambat, denda_kerusakan, total_denda):
        self.id_pengembalian = id_pengembalian
        self.id_pemesanan = id_pemesanan
        self.tanggal_kembali_aktual = tanggal_kembali_aktual
        self.kondisi = kondisi
        self.denda_terlambat = denda_terlambat
        self.denda_kerusakan = denda_kerusakan
        self.total_denda = total_denda

    def to_dict(self):
        return {
            "id_pengembalian": self.id_pengembalian,
            "id_pemesanan": self.id_pemesanan,
            "tanggal_kembali_aktual": self.tanggal_kembali_aktual,
            "kondisi": self.kondisi,
            "denda_terlambat": self.denda_terlambat,
            "denda_kerusakan": self.denda_kerusakan,
            "total_denda": self.total_denda
        }
