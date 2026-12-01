"""
SiRent versi web (Streamlit).

File ini hanya mengganti antarmuka (input()/print -> halaman web).
Seluruh logika data tetap memakai class SiRent di main.py dan class di folder models/.

Jalankan lokal :  streamlit run app.py
"""

from datetime import date
from pathlib import Path

import streamlit as st

from main import SiRent, DENDA_PER_HARI
from models import (
    Pelanggan, Admin, Kasir, Owner,
    Mobil, Motor,
    DetailPemesanan, Pemesanan,
    Pembayaran, Pengembalian,
)
from utils import hash_password, rupiah

st.set_page_config(page_title="SiRent - Rental Kendaraan", page_icon="🚗",
                   layout="wide")

BUKTI_DIR = Path(__file__).with_name("bukti_pembayaran")
TIPE_GAMBAR = (".png", ".jpg", ".jpeg")


# ---------------------------------------------------------------- UTILITAS UI

def flash(pesan, jenis="success"):
    """Simpan pesan agar tetap tampil setelah st.rerun()."""
    st.session_state["_flash"] = (jenis, pesan)


def tampilkan_flash():
    data = st.session_state.pop("_flash", None)
    if data:
        jenis, pesan = data
        getattr(st, jenis)(pesan)


def nama_pelanggan(app, id_pelanggan):
    p = app.cari_pengguna_id(id_pelanggan)
    return p.nama if p else "Tidak diketahui"


def label_kendaraan(k):
    return f"{k.id_kendaraan} - {k.merk} {k.model} ({k.jenis()}) - {rupiah(k.tarif)}/hari"


def tabel_kendaraan(app):
    if not app.kendaraan:
        st.info("Belum ada data kendaraan.")
        return
    baris = []
    for k in app.kendaraan:
        if isinstance(k, Mobil):
            spesifikasi = f"{k.jumlah_kursi} kursi"
        else:
            spesifikasi = f"{k.kapasitas_mesin} cc"
        baris.append({
            "ID": k.id_kendaraan,
            "Jenis": k.jenis(),
            "Kendaraan": f"{k.merk} {k.model}",
            "Tahun": k.tahun,
            "Nomor Polisi": k.nomor_polisi,
            "Spesifikasi": spesifikasi,
            "Tarif/hari": rupiah(k.tarif),
            "Status": k.status,
        })
    st.dataframe(baris, use_container_width=True, hide_index=True)


def tabel_pemesanan(app, daftar):
    if not daftar:
        st.info("Belum ada data pemesanan.")
        return
    baris = []
    for p in daftar:
        kendaraan = []
        for d in p.detail:
            k = app.cari_kendaraan(d.id_kendaraan)
            kendaraan.append(f"{k.merk} {k.model}" if k else d.id_kendaraan)
        mulai = min(d.tanggal_mulai for d in p.detail)
        kembali = max(d.tanggal_kembali for d in p.detail)
        peng = app.pengembalian_untuk(p.id_pemesanan)
        baris.append({
            "ID": p.id_pemesanan,
            "Pelanggan": nama_pelanggan(app, p.id_pelanggan),
            "Kendaraan": ", ".join(kendaraan),
            "Mulai": mulai,
            "Kembali": kembali,
            "Total": rupiah(p.total_biaya),
            "Denda": rupiah(peng.total_denda) if peng else "-",
            "Status": p.status,
        })
    st.dataframe(baris, use_container_width=True, hide_index=True)


def pilih_pemesanan(app, daftar, label, key):
    """Selectbox untuk memilih pemesanan; mengembalikan objek Pemesanan."""
    peta = {p.id_pemesanan: p for p in daftar}
    pilihan = st.selectbox(
        label, list(peta.keys()), key=key,
        format_func=lambda i: (
            f"{i} - {nama_pelanggan(app, peta[i].id_pelanggan)} - "
            f"{rupiah(peta[i].total_biaya)}"
        ),
    )
    return peta[pilihan]


# ------------------------------------------------------- HALAMAN BELUM LOGIN

def halaman_login(app):
    st.title("🚗 SiRent")
    st.caption("Sistem Informasi Rental Kendaraan")
    tab_login, tab_regis, tab_lupa = st.tabs(
        ["Login", "Registrasi Pelanggan", "Lupa Password"])

    with tab_login:
        with st.form("form_login"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            kirim = st.form_submit_button("Login", type="primary")
        if kirim:
            pengguna = app.cari_pengguna_username(username.strip())
            if pengguna and pengguna.verifikasi_password(password):
                st.session_state["user_id"] = pengguna.id_pengguna
                st.rerun()
            else:
                st.error("Username atau password salah.")
        with st.expander("Akun demo"):
            st.markdown(
                "| Role | Username | Password |\n|---|---|---|\n"
                "| Admin | admin | admin123 |\n"
                "| Kasir | kasir | kasir123 |\n"
                "| Owner | owner | owner123 |\n"
                "| Pelanggan | pelanggan | pelanggan123 |"
            )

    with tab_regis:
        with st.form("form_regis"):
            nama = st.text_input("Nama lengkap")
            username = st.text_input("Username", key="regis_user")
            telepon = st.text_input("Nomor telepon")
            password = st.text_input("Password (min. 6 karakter)",
                                     type="password", key="regis_pw")
            kirim = st.form_submit_button("Daftar")
        if kirim:
            if not (nama.strip() and username.strip() and telepon.strip() and password):
                st.error("Semua data wajib diisi.")
            elif len(password) < 6:
                st.error("Password minimal 6 karakter.")
            elif app.cari_pengguna_username(username.strip()):
                st.error("Username sudah digunakan.")
            else:
                app.pengguna.append(Pelanggan(
                    app.id_baru("P", app.pengguna, "id_pengguna"),
                    nama.strip(), username.strip(), hash_password(password),
                    nomor_telepon=telepon.strip(),
                ))
                app.simpan_data()
                st.success("Registrasi berhasil. Silakan login.")

    with tab_lupa:
        with st.form("form_lupa"):
            username = st.text_input("Username", key="lupa_user")
            telepon = st.text_input("Nomor telepon terdaftar", key="lupa_tel")
            baru = st.text_input("Password baru", type="password", key="lupa_pw1")
            konfirmasi = st.text_input("Konfirmasi password baru",
                                       type="password", key="lupa_pw2")
            kirim = st.form_submit_button("Reset password")
        if kirim:
            pengguna = app.cari_pengguna_username(username.strip())
            if not isinstance(pengguna, Pelanggan) or not pengguna.cocokkan_telepon(telepon.strip()):
                st.error("Data akun tidak cocok.")
            elif len(baru) < 6:
                st.error("Password minimal 6 karakter.")
            elif baru != konfirmasi:
                st.error("Konfirmasi password tidak sama.")
            else:
                pengguna.ubah_password(baru)
                app.simpan_data()
                st.success("Password berhasil diperbarui.")


# ----------------------------------------------------------------- PELANGGAN

def menu_pelanggan(app, user):
    tabs = st.tabs(["Daftar Kendaraan", "Cek Ketersediaan", "Buat Pemesanan",
                    "Pembayaran", "Riwayat Penyewaan"])

    with tabs[0]:
        tabel_kendaraan(app)

    with tabs[1]:
        if not app.kendaraan:
            st.info("Belum ada kendaraan.")
        else:
            peta = {k.id_kendaraan: k for k in app.kendaraan}
            idk = st.selectbox("Kendaraan", list(peta), key="cek_k",
                               format_func=lambda i: label_kendaraan(peta[i]))
            c1, c2 = st.columns(2)
            mulai = c1.date_input("Tanggal mulai", date.today(), key="cek_m")
            kembali = c2.date_input("Tanggal kembali", date.today(), key="cek_b")
            if st.button("Cek ketersediaan"):
                if kembali < mulai:
                    st.error("Tanggal kembali tidak boleh sebelum tanggal mulai.")
                elif app.periode_tersedia(peta[idk], mulai, kembali):
                    st.success("Kendaraan tersedia pada periode tersebut.")
                else:
                    st.warning("Kendaraan tidak tersedia pada periode tersebut.")

    with tabs[2]:
        if not app.kendaraan:
            st.info("Belum ada kendaraan.")
        else:
            peta = {k.id_kendaraan: k for k in app.kendaraan}
            idk = st.selectbox("Kendaraan yang ingin disewa", list(peta), key="pes_k",
                               format_func=lambda i: label_kendaraan(peta[i]))
            c1, c2 = st.columns(2)
            mulai = c1.date_input("Tanggal mulai sewa", date.today(),
                                  min_value=date.today(), key="pes_m")
            kembali = c2.date_input("Tanggal kembali", date.today(),
                                    min_value=date.today(), key="pes_b")
            if kembali < mulai:
                st.error("Tanggal kembali tidak boleh sebelum tanggal mulai.")
            else:
                kendaraan = peta[idk]
                durasi = (kembali - mulai).days + 1
                biaya = kendaraan.hitung_biaya(durasi)
                st.info(f"Durasi sewa: **{durasi} hari** · Estimasi biaya: **{rupiah(biaya)}**")
                if st.button("Ajukan pemesanan", type="primary"):
                    if not app.periode_tersedia(kendaraan, mulai, kembali):
                        st.error("Kendaraan tidak tersedia pada periode tersebut.")
                    else:
                        detail = DetailPemesanan(
                            app.id_baru("D", [d for p in app.pemesanan for d in p.detail],
                                        "id_detail"),
                            kendaraan.id_kendaraan, mulai.isoformat(),
                            kembali.isoformat(), biaya,
                        )
                        pesanan = Pemesanan(
                            app.id_baru("PS", app.pemesanan, "id_pemesanan"),
                            user.id_pengguna, [detail], biaya,
                        )
                        app.pemesanan.append(pesanan)
                        app.simpan_data()
                        flash(f"Pemesanan {pesanan.id_pemesanan} berhasil diajukan. "
                              "Menunggu pemeriksaan Admin.")
                        st.rerun()

    with tabs[3]:
        daftar = [
            p for p in app.pemesanan
            if p.id_pelanggan == user.id_pengguna
            and p.status == "Menunggu pembayaran"
            and app.pembayaran_untuk(p.id_pemesanan) is None
        ]
        if not daftar:
            st.info("Tidak ada pemesanan yang menunggu pembayaran.")
        else:
            pesanan = pilih_pemesanan(app, daftar, "Pemesanan yang akan dibayar", "bayar_p")
            st.write(f"Jumlah yang harus dibayar: **{rupiah(pesanan.total_biaya)}**")
            berkas = st.file_uploader("Unggah bukti pembayaran (PNG/JPG/PDF)",
                                      type=["png", "jpg", "jpeg", "pdf"])
            if st.button("Kirim bukti pembayaran", type="primary"):
                if berkas is None:
                    st.error("Bukti pembayaran wajib diunggah.")
                else:
                    id_bayar = app.id_baru("BY", app.pembayaran, "id_pembayaran")
                    BUKTI_DIR.mkdir(exist_ok=True)
                    tujuan = BUKTI_DIR / f"{id_bayar}_{Path(berkas.name).name}"
                    tujuan.write_bytes(berkas.getbuffer())
                    app.pembayaran.append(Pembayaran(
                        id_bayar, pesanan.id_pemesanan, pesanan.total_biaya,
                        f"{BUKTI_DIR.name}/{tujuan.name}",
                    ))
                    pesanan.status = "Menunggu verifikasi pembayaran"
                    app.simpan_data()
                    flash("Bukti pembayaran terkirim dan menunggu verifikasi Kasir.")
                    st.rerun()

    with tabs[4]:
        tabel_pemesanan(app, [p for p in app.pemesanan
                              if p.id_pelanggan == user.id_pengguna])


# --------------------------------------------------------------------- ADMIN

def menu_admin(app, user):
    tabs = st.tabs(["Kendaraan", "Tambah", "Ubah", "Hapus", "Pemesanan", "Pelanggan"])

    with tabs[0]:
        tabel_kendaraan(app)

    with tabs[1]:
        jenis = st.selectbox("Jenis", ["Mobil", "Motor"], key="add_jenis")
        c1, c2 = st.columns(2)
        merk = c1.text_input("Merk", key="add_merk")
        model = c2.text_input("Model", key="add_model")
        tahun = c1.number_input("Tahun", 1900, date.today().year + 1,
                                date.today().year, key="add_tahun")
        polisi = c2.text_input("Nomor polisi", key="add_polisi")
        tarif = c1.number_input("Tarif per hari (Rp)", 1, value=100000,
                                step=10000, key="add_tarif")
        if jenis == "Mobil":
            ekstra = c2.number_input("Jumlah kursi", 1, value=4, key="add_kursi")
        else:
            ekstra = c2.number_input("Kapasitas mesin (cc)", 1, value=125, key="add_cc")

        if st.button("Tambah kendaraan", type="primary"):
            polisi = polisi.strip().upper()
            if not (merk.strip() and model.strip() and polisi):
                st.error("Data kendaraan tidak boleh kosong.")
            elif any(k.nomor_polisi.lower() == polisi.lower() for k in app.kendaraan):
                st.error("Nomor polisi sudah terdaftar.")
            else:
                idk = app.id_baru("M" if jenis == "Mobil" else "MT",
                                  app.kendaraan, "id_kendaraan")
                if jenis == "Mobil":
                    baru = Mobil(idk, merk.strip(), model.strip(), int(tahun), polisi,
                                 int(tarif), jumlah_kursi=int(ekstra))
                else:
                    baru = Motor(idk, merk.strip(), model.strip(), int(tahun), polisi,
                                 int(tarif), kapasitas_mesin=int(ekstra))
                app.kendaraan.append(baru)
                app.simpan_data()
                flash(f"Kendaraan berhasil ditambahkan dengan ID {idk}.")
                st.rerun()

    with tabs[2]:
        if not app.kendaraan:
            st.info("Belum ada kendaraan.")
        else:
            peta = {k.id_kendaraan: k for k in app.kendaraan}
            idk = st.selectbox("Kendaraan yang diubah", list(peta), key="ubah_k",
                               format_func=lambda i: label_kendaraan(peta[i]))
            k = peta[idk]
            if k.status != "Tersedia":
                st.warning("Data kendaraan hanya dapat diubah saat status Tersedia.")
            else:
                merk = st.text_input("Merk", k.merk, key=f"ubah_merk_{idk}")
                model = st.text_input("Model", k.model, key=f"ubah_model_{idk}")
                tarif = st.number_input("Tarif per hari (Rp)", 1, value=int(k.tarif),
                                        step=10000, key=f"ubah_tarif_{idk}")
                if st.button("Simpan perubahan"):
                    if merk.strip():
                        k.merk = merk.strip()
                    if model.strip():
                        k.model = model.strip()
                    k.tarif = int(tarif)
                    app.simpan_data()
                    flash("Data kendaraan diperbarui.")
                    st.rerun()

    with tabs[3]:
        if not app.kendaraan:
            st.info("Belum ada kendaraan.")
        else:
            peta = {k.id_kendaraan: k for k in app.kendaraan}
            idk = st.selectbox("Kendaraan yang dihapus", list(peta), key="hapus_k",
                               format_func=lambda i: label_kendaraan(peta[i]))
            yakin = st.checkbox("Saya yakin ingin menghapus kendaraan ini")
            if st.button("Hapus kendaraan", disabled=not yakin):
                k = peta[idk]
                pernah_dipesan = any(d.id_kendaraan == k.id_kendaraan
                                     for p in app.pemesanan for d in p.detail)
                if k.status != "Tersedia" or pernah_dipesan:
                    st.error("Kendaraan memiliki riwayat/transaksi dan tidak dapat dihapus.")
                else:
                    app.kendaraan.remove(k)
                    app.simpan_data()
                    flash("Kendaraan berhasil dihapus.")
                    st.rerun()

    with tabs[4]:
        tabel_pemesanan(app, app.pemesanan)
        menunggu = [p for p in app.pemesanan if p.status == "Menunggu pemeriksaan Admin"]
        st.subheader("Menunggu pemeriksaan")
        if not menunggu:
            st.info("Tidak ada pemesanan yang menunggu pemeriksaan.")
        else:
            pesanan = pilih_pemesanan(app, menunggu, "Pilih pemesanan", "adm_p")
            c1, c2 = st.columns(2)
            if c1.button("✅ Setujui", use_container_width=True):
                pesanan.status = "Menunggu pembayaran"
                app.simpan_data()
                flash("Pemesanan disetujui. Pelanggan dapat mengirim bukti pembayaran.")
                st.rerun()
            if c2.button("❌ Tolak", use_container_width=True):
                pesanan.status = "Ditolak"
                app.simpan_data()
                flash("Pemesanan ditolak.", "warning")
                st.rerun()

    with tabs[5]:
        baris = [{"ID": p.id_pengguna, "Nama": p.nama, "Username": p.username,
                  "Telepon": p.nomor_telepon}
                 for p in app.pengguna if isinstance(p, Pelanggan)]
        st.dataframe(baris, use_container_width=True, hide_index=True)


# --------------------------------------------------------------------- KASIR

def tampilkan_bukti(bukti):
    """Menampilkan gambar bukti atau menyediakan unduhan untuk file lainnya."""
    if not bukti:
        st.warning("Belum ada file bukti pembayaran.")
        return

    # Data lama menyimpan path seperti "bukti_pembayaran/BY003_bukti.jpg".
    # Ambil nama file saja agar tidak diberikan ke Path.with_name().
    nama_file = Path(str(bukti).replace("\\\\", "/")).name
    jalur = BUKTI_DIR / nama_file

    if jalur.is_file():
        if jalur.suffix.lower() in TIPE_GAMBAR:
            st.image(str(jalur), caption=jalur.name, width=320)
        else:
            st.download_button(
                "Unduh bukti",
                data=jalur.read_bytes(),
                file_name=jalur.name,
                key=f"unduh_bukti_{nama_file}",
            )
    else:
        st.warning(f"File bukti pembayaran tidak ditemukan: {nama_file}")


def menu_kasir(app, user):
    tabs = st.tabs(["Verifikasi Pembayaran", "Proses Pengembalian",
                    "Data Pengembalian", "Semua Pemesanan"])

    with tabs[0]:
        menunggu = [b for b in app.pembayaran if b.status == "Menunggu verifikasi"]
        if not menunggu:
            st.info("Tidak ada pembayaran yang menunggu verifikasi.")
        else:
            peta = {b.id_pembayaran: b for b in menunggu}
            idb = st.selectbox(
                "Pilih pembayaran", list(peta), key="ver_b",
                format_func=lambda i: (f"{i} - Pesanan {peta[i].id_pemesanan} - "
                                       f"{rupiah(peta[i].jumlah)}"))
            bayar = peta[idb]
            tampilkan_bukti(bayar.bukti)
            c1, c2 = st.columns(2)
            if c1.button("✅ Verifikasi", use_container_width=True):
                pesanan = app.cari_pemesanan(bayar.id_pemesanan)
                bayar.status = "Terverifikasi"
                pesanan.status = "Disetujui - siap diserahkan"
                app.simpan_data()
                flash("Pembayaran terverifikasi. Kendaraan dapat diserahkan sesuai jadwal.")
                st.rerun()
            if c2.button("❌ Tolak", use_container_width=True):
                pesanan = app.cari_pemesanan(bayar.id_pemesanan)
                bayar.status = "Ditolak"
                pesanan.status = "Menunggu pembayaran"
                app.simpan_data()
                flash("Pembayaran ditolak. Pelanggan dapat mengirim ulang bukti.", "warning")
                st.rerun()

    with tabs[1]:
        daftar = [p for p in app.pemesanan
                  if p.status == "Disetujui - siap diserahkan"
                  and app.pengembalian_untuk(p.id_pemesanan) is None]
        if not daftar:
            st.info("Tidak ada pemesanan yang dapat diproses pengembaliannya.")
        else:
            pesanan = pilih_pemesanan(app, daftar, "Pilih pemesanan", "kb_p")
            aktual = st.date_input("Tanggal pengembalian aktual", date.today(), key="kb_t")
            rencana = max(date.fromisoformat(d.tanggal_kembali) for d in pesanan.detail)
            terlambat = max(0, (aktual - rencana).days)
            denda_terlambat = terlambat * DENDA_PER_HARI
            kondisi = st.radio("Kondisi kendaraan", ["Baik", "Rusak"],
                               horizontal=True, key="kb_kondisi")
            denda_rusak = 0
            if kondisi == "Rusak":
                denda_rusak = int(st.number_input("Denda kerusakan (Rp)", 0, value=0,
                                                  step=10000, key="kb_rusak"))
            total = denda_terlambat + denda_rusak
            st.info(f"Jadwal kembali: {rencana} · Terlambat: **{terlambat} hari** · "
                    f"Denda terlambat: **{rupiah(denda_terlambat)}** · "
                    f"Denda kerusakan: **{rupiah(denda_rusak)}** · "
                    f"Total denda: **{rupiah(total)}**")
            if st.button("Catat pengembalian", type="primary"):
                app.pengembalian.append(Pengembalian(
                    app.id_baru("KB", app.pengembalian, "id_pengembalian"),
                    pesanan.id_pemesanan, aktual.isoformat(), kondisi,
                    denda_terlambat, denda_rusak, total,
                ))
                pesanan.status = "Selesai"
                for d in pesanan.detail:
                    k = app.cari_kendaraan(d.id_kendaraan)
                    if k:
                        k.status = "Tersedia"
                app.simpan_data()
                flash(f"Pengembalian dicatat. Total denda: {rupiah(total)}.")
                st.rerun()

    with tabs[2]:
        if not app.pengembalian:
            st.info("Belum ada data pengembalian.")
        else:
            st.dataframe([{
                "ID": p.id_pengembalian, "Pesanan": p.id_pemesanan,
                "Tanggal kembali": p.tanggal_kembali_aktual, "Kondisi": p.kondisi,
                "Denda terlambat": rupiah(p.denda_terlambat),
                "Denda kerusakan": rupiah(p.denda_kerusakan),
                "Total denda": rupiah(p.total_denda),
            } for p in app.pengembalian], use_container_width=True, hide_index=True)

    with tabs[3]:
        tabel_pemesanan(app, app.pemesanan)


# --------------------------------------------------------------------- OWNER

def menu_owner(app, user):
    tabs = st.tabs(["Laporan Penyewaan", "Pembayaran & Pendapatan",
                    "Ketersediaan Kendaraan"])

    with tabs[0]:
        c1, c2, c3 = st.columns(3)
        c1.metric("Total pemesanan", len(app.pemesanan))
        c2.metric("Selesai", sum(p.status == "Selesai" for p in app.pemesanan))
        c3.metric("Ditolak", sum(p.status == "Ditolak" for p in app.pemesanan))
        tabel_pemesanan(app, app.pemesanan)

    with tabs[1]:
        valid = [b for b in app.pembayaran if b.status == "Terverifikasi"]
        total = sum(b.jumlah for b in valid)
        denda = sum(p.total_denda for p in app.pengembalian)
        c1, c2, c3 = st.columns(3)
        c1.metric("Pembayaran terverifikasi", rupiah(total))
        c2.metric("Denda tercatat", rupiah(denda))
        c3.metric("Total penerimaan", rupiah(total + denda))
        if app.pembayaran:
            st.dataframe([{
                "ID": b.id_pembayaran, "Pesanan": b.id_pemesanan,
                "Jumlah": rupiah(b.jumlah), "Status": b.status,
                "Tanggal": b.tanggal_bayar,
            } for b in app.pembayaran], use_container_width=True, hide_index=True)

    with tabs[2]:
        tersedia = sum(k.status == "Tersedia" for k in app.kendaraan)
        c1, c2, c3 = st.columns(3)
        c1.metric("Total kendaraan", len(app.kendaraan))
        c2.metric("Tersedia", tersedia)
        c3.metric("Tidak tersedia", len(app.kendaraan) - tersedia)
        tabel_kendaraan(app)


# ----------------------------------------------------------------- ENTRY POINT

MENU_PER_ROLE = {
    Pelanggan: menu_pelanggan,
    Admin: menu_admin,
    Kasir: menu_kasir,
    Owner: menu_owner,
}


def main():
    # Data dimuat ulang dari JSON setiap interaksi, jadi selalu terbaru.
    app = SiRent()
    user = app.cari_pengguna_id(st.session_state.get("user_id"))

    if user is None:
        st.session_state.pop("user_id", None)
        tampilkan_flash()
        halaman_login(app)
        return

    with st.sidebar:
        st.title("🚗 SiRent")
        st.write(f"**{user.nama}**")
        st.caption(f"Role: {user.role}")
        if st.button("Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    st.header(f"Menu {user.role}")
    tampilkan_flash()
    for kelas, fungsi in MENU_PER_ROLE.items():
        if isinstance(user, kelas):
            fungsi(app, user)
            break


main()
