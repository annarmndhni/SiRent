"""Fungsi pembantu SiRent: hashing password, validasi input, dan format tampilan."""

import hashlib
from datetime import date


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def input_tanggal(prompt):
    while True:
        nilai = input(prompt).strip()
        try:
            return date.fromisoformat(nilai)
        except ValueError:
            print("Format tanggal salah. Gunakan YYYY-MM-DD, contoh 2026-11-20.")


def input_angka(prompt, minimum=0):
    while True:
        try:
            nilai = int(input(prompt))
            if nilai < minimum:
                print(f"Masukkan angka minimal {minimum}.")
                continue
            return nilai
        except ValueError:
            print("Masukkan angka yang valid.")


def rupiah(nilai):
    return f"Rp{nilai:,.0f}".replace(",", ".")


def jeda():
    input("\nTekan Enter untuk melanjutkan...")
