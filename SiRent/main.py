"""
SiRent - Sistem Informasi Rental Kendaraan

Akun demo:
    Admin : admin / admin123
    Kasir : kasir / kasir123
    Owner : owner / owner123
    Pelanggan demo: pelanggan / pelanggan123

"""

from datetime import date
from pathlib import Path
import json

from models import (
    Pelanggan, Admin, Kasir, Owner,
    Mobil, Motor,
    DetailPemesanan, Pemesanan,
    Pembayaran, Pengembalian,
)
from utils import hash_password, input_tanggal, input_angka, rupiah, jeda


DATA_FILE = Path(__file__).with_name("sirent_data.json")
DENDA_PER_HARI = 50000
DENDA_KERUSAKAN_DEFAULT = 100000


# CLASS PENGENDALI SISTEM SIRENT
class SiRent:
    def __init__(self):
        self.pengguna = []
        self.kendaraan = []
        self.pemesanan = []
        self.pembayaran = []
        self.pengembalian = []
        self.muat_data()

    # PENYIMPANAN

    def simpan_data(self):
        data = {
            "pengguna": [p.to_dict() for p in self.pengguna],
            "kendaraan": [k.to_dict() for k in self.kendaraan],
            "pemesanan": [p.to_dict() for p in self.pemesanan],
            "pembayaran": [p.to_dict() for p in self.pembayaran],
            "pengembalian": [p.to_dict() for p in self.pengembalian]
        }
        DATA_FILE.write_text(json.dumps(data, indent=4, ensure_ascii=False),
                             encoding="utf-8")

    def muat_data(self):
        if not DATA_FILE.exists():
            self.buat_data_awal()
            self.simpan_data()
            return

        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            for item in data.get("pengguna", []):
                role = item["role"]
                kelas = {
                    "Pelanggan": Pelanggan,
                    "Admin": Admin,
                    "Kasir": Kasir,
                    "Owner": Owner
                }.get(role)
                if kelas:
                    self.pengguna.append(kelas(
                        id_pengguna=item["id_pengguna"],
                        nama=item["nama"],
                        username=item["username"],
                        password_hash=item["password_hash"],
                        nomor_telepon=item.get("nomor_telepon", "")
                    ))

            for item in data.get("kendaraan", []):
                kelas = Mobil if item["jenis"] == "Mobil" else Motor
                tambahan = {}
                if kelas is Mobil:
                    tambahan["jumlah_kursi"] = item.get("jumlah_kursi", 4)
                else:
                    tambahan["kapasitas_mesin"] = item.get("kapasitas_mesin", 125)
                self.kendaraan.append(kelas(
                    id_kendaraan=item["id_kendaraan"],
                    merk=item["merk"], model=item["model"],
                    tahun=item["tahun"], nomor_polisi=item["nomor_polisi"],
                    tarif=item["tarif"], status=item.get("status", "Tersedia"),
                    **tambahan
                ))

            for item in data.get("pemesanan", []):
                detail = [DetailPemesanan(**d) for d in item["detail"]]
                obj = Pemesanan(item["id_pemesanan"], item["id_pelanggan"],
                                detail, item["total_biaya"], item["status"])
                obj.tanggal_dibuat = item.get("tanggal_dibuat", "")
                self.pemesanan.append(obj)

            for item in data.get("pembayaran", []):
                obj = Pembayaran(item["id_pembayaran"], item["id_pemesanan"],
                                 item["jumlah"], item["bukti"], item["status"])
                obj.tanggal_bayar = item.get("tanggal_bayar", "")
                self.pembayaran.append(obj)

            for item in data.get("pengembalian", []):
                self.pengembalian.append(Pengembalian(**item))

        except (json.JSONDecodeError, KeyError, TypeError) as error:
            print("Data tersimpan tidak dapat dibaca:", error)
            print("Buat file data baru agar program dapat dijalankan.")
            self.buat_data_awal()
            self.simpan_data()

    def buat_data_awal(self):
        self.pengguna = [
            Admin("A001", "Admin SiRent", "admin", hash_password("admin123")),
            Kasir("K001", "Kasir SiRent", "kasir", hash_password("kasir123")),
            Owner("O001", "Owner SiRent", "owner", hash_password("owner123")),
            Pelanggan("P001", "Pelanggan Demo", "pelanggan",
                      hash_password("pelanggan123"), nomor_telepon="081234567890")
        ]
        self.kendaraan = [
            Mobil("M001", "Toyota", "Avanza", 2022, "R 1001 AA",
                  350000, jumlah_kursi=7),
            Mobil("M002", "Honda", "Brio", 2021, "R 1002 BB",
                  300000, jumlah_kursi=5),
            Motor("MT001", "Honda", "Vario 125", 2023, "R 2001 CC",
                  100000, kapasitas_mesin=125),
            Motor("MT002", "Yamaha", "NMAX", 2022, "R 2002 DD",
                  150000, kapasitas_mesin=155)
        ]

    # PENCARIAN

    def cari_pengguna_username(self, username):
        for pengguna in self.pengguna:
            if pengguna.username.lower() == username.lower():
                return pengguna
        return None

    def cari_pengguna_id(self, id_pengguna):
        for pengguna in self.pengguna:
            if pengguna.id_pengguna == id_pengguna:
                return pengguna
        return None

    def cari_kendaraan(self, id_kendaraan):
        for kendaraan in self.kendaraan:
            if kendaraan.id_kendaraan.upper() == id_kendaraan.upper():
                return kendaraan
        return None

    def cari_pemesanan(self, id_pemesanan):
        for pesanan in self.pemesanan:
            if pesanan.id_pemesanan.upper() == id_pemesanan.upper():
                return pesanan
        return None

    def pembayaran_untuk(self, id_pemesanan):
        for pembayaran in self.pembayaran:
            if pembayaran.id_pemesanan == id_pemesanan:
                return pembayaran
        return None

    def pengembalian_untuk(self, id_pemesanan):
        for pengembalian in self.pengembalian:
            if pengembalian.id_pemesanan == id_pemesanan:
                return pengembalian
        return None

    def id_baru(self, prefix, daftar, atribut):
        nomor = len(daftar) + 1
        kandidat = f"{prefix}{nomor:03d}"
        while any(getattr(obj, atribut) == kandidat for obj in daftar):
            nomor += 1
            kandidat = f"{prefix}{nomor:03d}"
        return kandidat

    # AUTENTIKASI 

    def registrasi(self):
        print("\n===== REGISTRASI PELANGGAN =====")
        nama = input("Nama lengkap: ").strip()
        username = input("Username: ").strip()
        telepon = input("Nomor telepon: ").strip()
        password = input("Password: ")

        if not nama or not username or not telepon or not password:
            print("Semua data wajib diisi.")
            return
        if self.cari_pengguna_username(username):
            print("Username sudah digunakan.")
            return

        pelanggan = Pelanggan(
            self.id_baru("P", self.pengguna, "id_pengguna"),
            nama, username, hash_password(password),
            nomor_telepon=telepon
        )
        self.pengguna.append(pelanggan)
        self.simpan_data()
        print("Registrasi berhasil. Silakan login.")

    def login(self):
        print("\n========== LOGIN SIRENT ==========")
        username = input("Username: ").strip()
        password = input("Password: ")
        pengguna = self.cari_pengguna_username(username)

        if pengguna and pengguna.verifikasi_password(password):
            print(f"\nSelamat datang, {pengguna.nama} ({pengguna.role}).")
            return pengguna

        print("Username atau password salah.")
        return None

    def lupa_password(self):
        print("\n========== LUPA PASSWORD ==========")
        username = input("Username: ").strip()
        telepon = input("Nomor telepon terdaftar: ").strip()
        pengguna = self.cari_pengguna_username(username)

        if not isinstance(pengguna, Pelanggan) or not pengguna.cocokkan_telepon(telepon):
            print("Data akun tidak cocok.")
            return

        password_baru = input("Password baru: ")
        konfirmasi = input("Konfirmasi password baru: ")
        if len(password_baru) < 6:
            print("Password minimal 6 karakter.")
            return
        if password_baru != konfirmasi:
            print("Konfirmasi password tidak sama.")
            return

        pengguna.ubah_password(password_baru)
        self.simpan_data()
        print("Password berhasil diperbarui.")

    # KENDARAAN 

    def tampilkan_kendaraan(self):
        print("\n================ DAFTAR KENDARAAN ================")
        if not self.kendaraan:
            print("Belum ada data kendaraan.")
        for kendaraan in self.kendaraan:
            kendaraan.tampilkan_info()

    def tambah_kendaraan(self):
        print("\n===== TAMBAH KENDARAAN =====")
        jenis = input("Jenis (mobil/motor): ").strip().lower()
        if jenis not in ("mobil", "motor"):
            print("Jenis kendaraan tidak valid.")
            return

        merk = input("Merk: ").strip()
        model = input("Model: ").strip()
        tahun = input_angka("Tahun: ", 1900)
        polisi = input("Nomor polisi: ").strip().upper()
        tarif = input_angka("Tarif sewa per hari (Rp): ", 1)

        if not merk or not model or not polisi:
            print("Data kendaraan tidak boleh kosong.")
            return
        if any(k.nomor_polisi.lower() == polisi.lower() for k in self.kendaraan):
            print("Nomor polisi sudah terdaftar.")
            return

        id_kendaraan = self.id_baru(
            "M" if jenis == "mobil" else "MT",
            self.kendaraan, "id_kendaraan"
        )
        if jenis == "mobil":
            kursi = input_angka("Jumlah kursi: ", 1)
            kendaraan = Mobil(id_kendaraan, merk, model, tahun, polisi,
                              tarif, jumlah_kursi=kursi)
        else:
            mesin = input_angka("Kapasitas mesin (cc): ", 1)
            kendaraan = Motor(id_kendaraan, merk, model, tahun, polisi,
                              tarif, kapasitas_mesin=mesin)

        self.kendaraan.append(kendaraan)
        self.simpan_data()
        print("Kendaraan berhasil ditambahkan dengan ID", id_kendaraan)

    def ubah_kendaraan(self):
        self.tampilkan_kendaraan()
        id_kendaraan = input("\nID kendaraan yang akan diubah: ").strip()
        kendaraan = self.cari_kendaraan(id_kendaraan)
        if not kendaraan:
            print("Kendaraan tidak ditemukan.")
            return
        if kendaraan.status != "Tersedia":
            print("Data kendaraan hanya dapat diubah saat status Tersedia.")
            return

        merk = input(f"Merk [{kendaraan.merk}]: ").strip()
        model = input(f"Model [{kendaraan.model}]: ").strip()
        tarif = input(f"Tarif [{kendaraan.tarif}]: ").strip()
        if merk:
            kendaraan.merk = merk
        if model:
            kendaraan.model = model
        if tarif:
            try:
                nilai = int(tarif)
                if nilai <= 0:
                    raise ValueError
                kendaraan.tarif = nilai
            except ValueError:
                print("Tarif tidak valid; tarif lama dipertahankan.")
        self.simpan_data()
        print("Data kendaraan diperbarui.")

    def hapus_kendaraan(self):
        self.tampilkan_kendaraan()
        id_kendaraan = input("\nID kendaraan yang akan dihapus: ").strip()
        kendaraan = self.cari_kendaraan(id_kendaraan)
        if not kendaraan:
            print("Kendaraan tidak ditemukan.")
            return

        pernah_dipesan = any(
            d.id_kendaraan == kendaraan.id_kendaraan
            for p in self.pemesanan for d in p.detail
        )
        if kendaraan.status != "Tersedia" or pernah_dipesan:
            print("Kendaraan memiliki riwayat/transaksi dan tidak dapat dihapus.")
            return

        self.kendaraan.remove(kendaraan)
        self.simpan_data()
        print("Kendaraan berhasil dihapus.")

    def periode_tersedia(self, kendaraan, mulai, kembali):
        for pesanan in self.pemesanan:
            if pesanan.status in ("Ditolak", "Dibatalkan", "Selesai"):
                continue
            for detail in pesanan.detail:
                if detail.id_kendaraan != kendaraan.id_kendaraan:
                    continue
                awal_lama = date.fromisoformat(detail.tanggal_mulai)
                akhir_lama = date.fromisoformat(detail.tanggal_kembali)
                if mulai <= akhir_lama and kembali >= awal_lama:
                    return False
        return kendaraan.status == "Tersedia"

    def cek_ketersediaan(self):
        self.tampilkan_kendaraan()
        id_kendaraan = input("\nID kendaraan: ").strip()
        kendaraan = self.cari_kendaraan(id_kendaraan)
        if not kendaraan:
            print("Kendaraan tidak ditemukan.")
            return
        mulai = input_tanggal("Tanggal mulai (YYYY-MM-DD): ")
        kembali = input_tanggal("Tanggal kembali (YYYY-MM-DD): ")
        if kembali < mulai:
            print("Tanggal kembali tidak boleh sebelum tanggal mulai.")
            return
        tersedia = self.periode_tersedia(kendaraan, mulai, kembali)
        print("Kendaraan tersedia." if tersedia else "Kendaraan tidak tersedia pada periode tersebut.")

    # PEMESANAN 

    def buat_pemesanan(self, pelanggan):
        self.tampilkan_kendaraan()
        id_kendaraan = input("\nID kendaraan yang ingin disewa: ").strip()
        kendaraan = self.cari_kendaraan(id_kendaraan)
        if not kendaraan:
            print("Kendaraan tidak ditemukan.")
            return

        mulai = input_tanggal("Tanggal mulai sewa (YYYY-MM-DD): ")
        kembali = input_tanggal("Tanggal kembali (YYYY-MM-DD): ")
        if kembali < mulai:
            print("Tanggal kembali tidak boleh sebelum tanggal mulai.")
            return
        if mulai < date.today():
            print("Tanggal mulai tidak boleh berada di masa lalu.")
            return
        if not self.periode_tersedia(kendaraan, mulai, kembali):
            print("Kendaraan tidak tersedia pada periode tersebut.")
            return

        durasi = (kembali - mulai).days + 1
        biaya = kendaraan.hitung_biaya(durasi)
        print(f"Durasi sewa : {durasi} hari")
        print(f"Estimasi    : {rupiah(biaya)}")
        konfirmasi = input("Ajukan pemesanan? (y/n): ").strip().lower()
        if konfirmasi != "y":
            print("Pemesanan dibatalkan.")
            return

        detail = DetailPemesanan(
            self.id_baru("D", [d for p in self.pemesanan for d in p.detail],
                         "id_detail"),
            kendaraan.id_kendaraan, mulai.isoformat(),
            kembali.isoformat(), biaya
        )
        pesanan = Pemesanan(
            self.id_baru("PS", self.pemesanan, "id_pemesanan"),
            pelanggan.id_pengguna, [detail], biaya
        )
        self.pemesanan.append(pesanan)
        self.simpan_data()
        print("Pemesanan berhasil diajukan. ID:", pesanan.id_pemesanan)
        print("Menunggu pemeriksaan Admin.")

    def tampilkan_pemesanan(self, daftar=None):
        daftar = self.pemesanan if daftar is None else daftar
        if not daftar:
            print("Belum ada data pemesanan.")
            return
        for p in daftar:
            pelanggan = self.cari_pengguna_id(p.id_pelanggan)
            nama = pelanggan.nama if pelanggan else "Tidak diketahui"
            print(f"\n{p.id_pemesanan} | {nama} | {rupiah(p.total_biaya)} | {p.status}")
            for d in p.detail:
                k = self.cari_kendaraan(d.id_kendaraan)
                nama_kendaraan = f"{k.merk} {k.model}" if k else d.id_kendaraan
                print(f"  - {nama_kendaraan}: {d.tanggal_mulai} s.d. {d.tanggal_kembali}")

    def kelola_pemesanan_admin(self):
        self.tampilkan_pemesanan()
        id_pemesanan = input("\nID pemesanan: ").strip()
        pesanan = self.cari_pemesanan(id_pemesanan)
        if not pesanan:
            print("Pemesanan tidak ditemukan.")
            return
        if pesanan.status != "Menunggu pemeriksaan Admin":
            print("Pemesanan ini tidak sedang menunggu pemeriksaan Admin.")
            return

        print("1. Setujui pemesanan")
        print("2. Tolak pemesanan")
        pilihan = input("Pilih: ").strip()
        if pilihan == "1":
            pesanan.status = "Menunggu pembayaran"
            print("Pemesanan disetujui. Pelanggan dapat mengirim bukti pembayaran.")
        elif pilihan == "2":
            pesanan.status = "Ditolak"
            print("Pemesanan ditolak.")
        else:
            print("Pilihan tidak valid.")
            return
        self.simpan_data()

    def riwayat_pelanggan(self, pelanggan):
        daftar = [p for p in self.pemesanan if p.id_pelanggan == pelanggan.id_pengguna]
        self.tampilkan_pemesanan(daftar)

    def daftar_pelanggan(self):
        print("\n===== DATA PELANGGAN =====")
        for p in self.pengguna:
            if isinstance(p, Pelanggan):
                print(f"{p.id_pengguna} | {p.nama} | {p.username} | {p.nomor_telepon}")

    # PEMBAYARAN 

    def lakukan_pembayaran(self, pelanggan):
        daftar = [
            p for p in self.pemesanan
            if p.id_pelanggan == pelanggan.id_pengguna
            and p.status == "Menunggu pembayaran"
            and self.pembayaran_untuk(p.id_pemesanan) is None
        ]
        if not daftar:
            print("Tidak ada pemesanan yang menunggu pembayaran.")
            return
        self.tampilkan_pemesanan(daftar)
        id_pemesanan = input("\nID pemesanan yang akan dibayar: ").strip()
        pesanan = self.cari_pemesanan(id_pemesanan)
        if pesanan not in daftar:
            print("Pemesanan tidak valid.")
            return

        bukti = input("Nama/lokasi file bukti pembayaran: ").strip()
        if not bukti:
            print("Bukti pembayaran wajib diisi.")
            return

        pembayaran = Pembayaran(
            self.id_baru("BY", self.pembayaran, "id_pembayaran"),
            pesanan.id_pemesanan, pesanan.total_biaya, bukti
        )
        self.pembayaran.append(pembayaran)
        pesanan.status = "Menunggu verifikasi pembayaran"
        self.simpan_data()
        print("Bukti pembayaran berhasil dikirim dan menunggu verifikasi Kasir.")

    def daftar_pembayaran_menunggu(self):
        daftar = [p for p in self.pembayaran if p.status == "Menunggu verifikasi"]
        if not daftar:
            print("Tidak ada pembayaran yang menunggu verifikasi.")
        for b in daftar:
            print(
                f"{b.id_pembayaran} | Pesanan {b.id_pemesanan} | "
                f"{rupiah(b.jumlah)} | Bukti: {b.bukti} | "
                f"Status: {b.status}"
            )

    def verifikasi_pembayaran(self):
        self.daftar_pembayaran_menunggu()
        id_pembayaran = input("\nID pembayaran: ").strip()
        pembayaran = next(
            (b for b in self.pembayaran if b.id_pembayaran == id_pembayaran),
            None
        )
        if not pembayaran or pembayaran.status != "Menunggu verifikasi":
            print("Pembayaran tidak ditemukan atau sudah diproses.")
            return

        print("1. Verifikasi / setujui")
        print("2. Tolak")
        pilihan = input("Pilih: ").strip()
        pesanan = self.cari_pemesanan(pembayaran.id_pemesanan)

        if pilihan == "1":
            pembayaran.status = "Terverifikasi"
            pesanan.status = "Disetujui - siap diserahkan"
            print("Pembayaran terverifikasi. Kendaraan dapat diserahkan sesuai jadwal.")
        elif pilihan == "2":
            pembayaran.status = "Ditolak"
            pesanan.status = "Menunggu pembayaran"
            print("Pembayaran ditolak. Pelanggan dapat mengirim ulang bukti pembayaran.")
        else:
            print("Pilihan tidak valid.")
            return
        self.simpan_data()

    # PENGEMBALIAN DAN DENDA 

    def proses_pengembalian(self):
        daftar = [
            p for p in self.pemesanan
            if p.status == "Disetujui - siap diserahkan"
            and self.pengembalian_untuk(p.id_pemesanan) is None
        ]
        if not daftar:
            print("Tidak ada pemesanan yang dapat diproses pengembaliannya.")
            return
        self.tampilkan_pemesanan(daftar)
        id_pemesanan = input("\nID pemesanan: ").strip()
        pesanan = self.cari_pemesanan(id_pemesanan)
        if pesanan not in daftar:
            print("Pemesanan tidak valid.")
            return

        tanggal_aktual = input_tanggal("Tanggal pengembalian aktual (YYYY-MM-DD): ")
        tanggal_rencana = max(
            date.fromisoformat(d.tanggal_kembali) for d in pesanan.detail
        )
        terlambat = max(0, (tanggal_aktual - tanggal_rencana).days)
        denda_terlambat = terlambat * DENDA_PER_HARI

        print("Kondisi kendaraan:")
        print("1. Baik")
        print("2. Rusak")
        kondisi = input("Pilih: ").strip()
        if kondisi not in ("1", "2"):
            print("Pilihan kondisi tidak valid.")
            return
        kondisi_teks = "Baik" if kondisi == "1" else "Rusak"
        denda_kerusakan = 0
        if kondisi == "2":
            denda_kerusakan = input_angka(
                f"Masukkan denda kerusakan (default contoh {DENDA_KERUSAKAN_DEFAULT}): ", 0
            )
            if denda_kerusakan == 0:
                print("Nilai 0 berarti tidak ada denda kerusakan yang dicatat.")

        total = denda_terlambat + denda_kerusakan
        pengembalian = Pengembalian(
            self.id_baru("KB", self.pengembalian, "id_pengembalian"),
            pesanan.id_pemesanan, tanggal_aktual.isoformat(), kondisi_teks,
            denda_terlambat, denda_kerusakan, total
        )
        self.pengembalian.append(pengembalian)
        pesanan.status = "Selesai"

        for detail in pesanan.detail:
            kendaraan = self.cari_kendaraan(detail.id_kendaraan)
            if kendaraan:
                kendaraan.status = "Tersedia"

        self.simpan_data()
        print("\nPengembalian berhasil dicatat.")
        print("Keterlambatan:", terlambat, "hari")
        print("Denda terlambat:", rupiah(denda_terlambat))
        print("Denda kerusakan:", rupiah(denda_kerusakan))
        print("Total denda:", rupiah(total))

    def tampilkan_pengembalian(self):
        if not self.pengembalian:
            print("Belum ada data pengembalian.")
            return
        for p in self.pengembalian:
            print(
                f"{p.id_pengembalian} | Pesanan {p.id_pemesanan} | "
                f"Tanggal: {p.tanggal_kembali_aktual} | Kondisi: {p.kondisi} | "
                f"Denda: {rupiah(p.total_denda)}"
            )

    # LAPORAN OWNER 

    def laporan_penyewaan(self):
        print("\n========== LAPORAN PENYEWAAN ==========")
        self.tampilkan_pemesanan()
        print("\nJumlah seluruh pemesanan:", len(self.pemesanan))
        print("Pemesanan selesai:", sum(p.status == "Selesai" for p in self.pemesanan))
        print("Pemesanan ditolak:", sum(p.status == "Ditolak" for p in self.pemesanan))

    def laporan_pendapatan(self):
        pembayaran_valid = [b for b in self.pembayaran if b.status == "Terverifikasi"]
        total = sum(b.jumlah for b in pembayaran_valid)
        total_denda = sum(p.total_denda for p in self.pengembalian)
        print("\n===== LAPORAN PEMBAYARAN DAN PENDAPATAN =====")
        for b in self.pembayaran:
            print(
                f"{b.id_pembayaran} | Pesanan {b.id_pemesanan} | "
                f"{rupiah(b.jumlah)} | {b.status}"
            )
        print("Total pembayaran terverifikasi:", rupiah(total))
        print("Total denda tercatat:", rupiah(total_denda))
        print("Total penerimaan tercatat:", rupiah(total + total_denda))

    def pantau_kendaraan(self):
        self.tampilkan_kendaraan()
        tersedia = sum(k.status == "Tersedia" for k in self.kendaraan)
        print(f"\nTotal kendaraan: {len(self.kendaraan)}")
        print(f"Kendaraan berstatus tersedia: {tersedia}")
        print(f"Kendaraan berstatus tidak tersedia: {len(self.kendaraan) - tersedia}")

    # MENU BERDASARKAN ROLE

    def jalankan_menu_pengguna(self, pengguna):
        while True:
            pengguna.tampilkan_menu()
            pilihan = input("Pilih menu: ").strip()

            if pilihan == "0":
                print("Logout berhasil.")
                break

            if isinstance(pengguna, Pelanggan):
                if pilihan == "1":
                    self.tampilkan_kendaraan()
                elif pilihan == "2":
                    self.cek_ketersediaan()
                elif pilihan == "3":
                    self.buat_pemesanan(pengguna)
                elif pilihan == "4":
                    self.lakukan_pembayaran(pengguna)
                elif pilihan == "5":
                    self.riwayat_pelanggan(pengguna)
                else:
                    print("Pilihan tidak valid.")

            elif isinstance(pengguna, Admin):
                if pilihan == "1":
                    self.tampilkan_kendaraan()
                elif pilihan == "2":
                    self.tambah_kendaraan()
                elif pilihan == "3":
                    self.ubah_kendaraan()
                elif pilihan == "4":
                    self.hapus_kendaraan()
                elif pilihan == "5":
                    self.kelola_pemesanan_admin()
                elif pilihan == "6":
                    self.daftar_pelanggan()
                else:
                    print("Pilihan tidak valid.")

            elif isinstance(pengguna, Kasir):
                if pilihan == "1":
                    self.daftar_pembayaran_menunggu()
                elif pilihan == "2":
                    self.verifikasi_pembayaran()
                elif pilihan == "3":
                    self.proses_pengembalian()
                elif pilihan == "4":
                    self.tampilkan_pengembalian()
                elif pilihan == "5":
                    self.tampilkan_pemesanan()
                else:
                    print("Pilihan tidak valid.")

            elif isinstance(pengguna, Owner):
                if pilihan == "1":
                    self.laporan_penyewaan()
                elif pilihan == "2":
                    self.laporan_pendapatan()
                elif pilihan == "3":
                    self.pantau_kendaraan()
                else:
                    print("Pilihan tidak valid.")

            self.simpan_data()
            jeda()

    # MENU UTAMA

    def jalankan(self):
        while True:
            print("""
=================================================
       SISTEM INFORMASI RENTAL KENDARAAN
                     SiRent
=================================================
1. Login
2. Registrasi pelanggan
3. Lupa password pelanggan
0. Keluar
""")
            pilihan = input("Pilih menu: ").strip()

            if pilihan == "1":
                pengguna = self.login()
                if pengguna:
                    self.jalankan_menu_pengguna(pengguna)
            elif pilihan == "2":
                self.registrasi()
                jeda()
            elif pilihan == "3":
                self.lupa_password()
                jeda()
            elif pilihan == "0":
                self.simpan_data()
                print("Terima kasih telah menggunakan SiRent.")
                break
            else:
                print("Pilihan tidak valid.")
                jeda()


# EKSEKUSI PROGRAM

if __name__ == "__main__":
    aplikasi = SiRent()
    aplikasi.jalankan()
