from datetime import datetime


class DetailPemesanan:

    def __init__(self, id_detail, id_kendaraan, tanggal_mulai,
                 tanggal_kembali, biaya):
        self.id_detail = id_detail
        self.id_kendaraan = id_kendaraan
        self.tanggal_mulai = tanggal_mulai
        self.tanggal_kembali = tanggal_kembali
        self.biaya = biaya

    def to_dict(self):
        return {
            "id_detail": self.id_detail,
            "id_kendaraan": self.id_kendaraan,
            "tanggal_mulai": self.tanggal_mulai,
            "tanggal_kembali": self.tanggal_kembali,
            "biaya": self.biaya
        }


class Pemesanan:

    def __init__(self, id_pemesanan, id_pelanggan, detail,
                 total_biaya, status="Menunggu pemeriksaan Admin"):
        self.id_pemesanan = id_pemesanan
        self.id_pelanggan = id_pelanggan
        self.detail = detail
        self.total_biaya = total_biaya
        self.status = status
        self.tanggal_dibuat = datetime.now().isoformat(timespec="seconds")

    def to_dict(self):
        return {
            "id_pemesanan": self.id_pemesanan,
            "id_pelanggan": self.id_pelanggan,
            "detail": [d.to_dict() for d in self.detail],
            "total_biaya": self.total_biaya,
            "status": self.status,
            "tanggal_dibuat": self.tanggal_dibuat
        }
