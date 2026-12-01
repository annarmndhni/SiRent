from abc import ABC, abstractmethod
from utils.validator import hash_password

class Pengguna(ABC):
    ROLE = ''

    def __init__(self, id_pengguna, nama, username, password_hash, nomor_telepon='', role=None):
        self.id_pengguna = id_pengguna
        self.nama = nama
        self.username = username
        self.__password_hash = password_hash
        self.nomor_telepon = nomor_telepon
        # Role selalu ditentukan oleh class turunan, parameter role diabaikan
        self.role = self.ROLE

    def verifikasi_password(self, password):
        return self.__password_hash == hash_password(password)

    def ubah_password(self, password_baru):
        self.__password_hash = hash_password(password_baru)

    def cocokkan_telepon(self, nomor):
        return self.nomor_telepon == nomor

    def to_dict(self):
        return {
            'id_pengguna': self.id_pengguna,
            'nama': self.nama,
            'username': self.username,
            'password_hash': self.__password_hash,
            'nomor_telepon': self.nomor_telepon,
            'role': self.role,
        }

    @abstractmethod
    def tampilkan_menu(self):
        pass


class Pelanggan(Pengguna):
    ROLE = 'Pelanggan'

    def tampilkan_menu(self):
        print(
            '\n========== MENU PELANGGAN ==========\n'
            '1. Lihat daftar kendaraan\n'
            '2. Cek ketersediaan kendaraan\n'
            '3. Buat pemesanan\n'
            '4. Lakukan pembayaran / kirim bukti\n'
            '5. Lihat riwayat penyewaan\n'
            '0. Logout\n'
        )


class Admin(Pengguna):
    ROLE = 'Admin'

    def tampilkan_menu(self):
        print(
            '\n============= MENU ADMIN ============\n'
            '1. Lihat daftar kendaraan\n'
            '2. Tambah kendaraan\n'
            '3. Ubah data kendaraan\n'
            '4. Hapus kendaraan\n'
            '5. Lihat dan kelola pemesanan\n'
            '6. Lihat data pelanggan\n'
            '0. Logout\n'
        )


class Kasir(Pengguna):
    ROLE = 'Kasir'

    def tampilkan_menu(self):
        print(
            '\n============= MENU KASIR ============\n'
            '1. Lihat pembayaran menunggu verifikasi\n'
            '2. Verifikasi pembayaran\n'
            '3. Proses pengembalian kendaraan\n'
            '4. Lihat seluruh pengembalian\n'
            '5. Lihat seluruh pemesanan\n'
            '0. Logout\n'
        )


class Owner(Pengguna):
    ROLE = 'Owner'

    def tampilkan_menu(self):
        print(
            '\n============= MENU OWNER ============\n'
            '1. Laporan penyewaan\n'
            '2. Laporan pembayaran dan pendapatan\n'
            '3. Pantau ketersediaan kendaraan\n'
            '0. Logout\n'
        )
