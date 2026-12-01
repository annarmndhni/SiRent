from abc import ABC, abstractmethod
from utils.validator import rupiah


class Kendaraan(ABC):

    def __init__(self, id_kendaraan, merk, model, tahun, nomor_polisi,
                 tarif, status="Tersedia"):
        self.id_kendaraan = id_kendaraan
        self.merk = merk
        self.model = model
        self.tahun = tahun
        self.nomor_polisi = nomor_polisi
        self.tarif = tarif
        self.status = status

    @abstractmethod
    def hitung_biaya(self, durasi):
        pass

    @abstractmethod
    def jenis(self):
        pass

    def tampilkan_info(self):
        print(
            f"{self.id_kendaraan} | {self.jenis():6} | "
            f"{self.merk} {self.model} ({self.tahun}) | "
            f"{self.nomor_polisi} | {rupiah(self.tarif)}/hari | {self.status}"
        )

    def to_dict(self):
        return {
            "id_kendaraan": self.id_kendaraan,
            "merk": self.merk,
            "model": self.model,
            "tahun": self.tahun,
            "nomor_polisi": self.nomor_polisi,
            "tarif": self.tarif,
            "status": self.status,
            "jenis": self.jenis()
        }


class Mobil(Kendaraan):

    def __init__(self, *args, jumlah_kursi=4, **kwargs):
        super().__init__(*args, **kwargs)
        self.jumlah_kursi = jumlah_kursi

    def hitung_biaya(self, durasi):
        return self.tarif * durasi

    def jenis(self):
        return "Mobil"

    def to_dict(self):
        data = super().to_dict()
        data["jumlah_kursi"] = self.jumlah_kursi
        return data


class Motor(Kendaraan):

    def __init__(self, *args, kapasitas_mesin=125, **kwargs):
        super().__init__(*args, **kwargs)
        self.kapasitas_mesin = kapasitas_mesin

    def hitung_biaya(self, durasi):
        return self.tarif * durasi

    def jenis(self):
        return "Motor"

    def to_dict(self):
        data = super().to_dict()
        data["kapasitas_mesin"] = self.kapasitas_mesin
        return data
