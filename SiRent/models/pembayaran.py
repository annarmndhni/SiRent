from datetime import datetime

class Pembayaran:

    def __init__(self, id_pembayaran, id_pemesanan, jumlah,
                 bukti, status="Menunggu verifikasi"):
        self.id_pembayaran = id_pembayaran
        self.id_pemesanan = id_pemesanan
        self.jumlah = jumlah
        self.bukti = bukti
        self.status = status
        self.tanggal_bayar = datetime.now().isoformat(timespec="seconds")

    def to_dict(self):
        return {
            "id_pembayaran": self.id_pembayaran,
            "id_pemesanan": self.id_pemesanan,
            "jumlah": self.jumlah,
            "bukti": self.bukti,
            "status": self.status,
            "tanggal_bayar": self.tanggal_bayar
        }
