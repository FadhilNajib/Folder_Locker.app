#!/usr/bin/env python3
# ==================================================
# FOLDER LOCKER 
# ==================================================
# Fitur:
# - Login + Password Hashing (SHA-256)
# - Menambahkan / melihat / menghapus folder terkunci
# - Mengunci & membuka folder dengan mengganti atribut OS
# - Ganti password
# - Penyimpanan data JSON
# ==================================================

import os
import json
import hashlib
import getpass
import ctypes
from pathlib import Path

DATA_FILE = "locker_data.json"

class FolderLocker:
    def __init__(self):
        self.data = {
            "password_hash": None,
            "locked_folders": {}
        }
        self.load_data()

    # -----------------------------
    # JSON HANDLING
    # -----------------------------
    def load_data(self):
        if Path(DATA_FILE).exists():
            with open(DATA_FILE, "r") as f:
                self.data = json.load(f)
        else:
            self.save_data()

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.data, f, indent=4)

    # -----------------------------
    # PASSWORD SYSTEM
    # -----------------------------
    def hash(self, text):
        return hashlib.sha256(text.encode()).hexdigest()

    def setup_password(self):
        print("=== SETUP PASSWORD AWAL ===")
        pw = getpass.getpass("Buat password baru: ")
        ulang = getpass.getpass("Ulangi password: ")

        if pw != ulang:
            print("❌ Password tidak cocok!")
            return self.setup_password()

        self.data["password_hash"] = self.hash(pw)
        self.save_data()
        print("✔ Password berhasil diset!")

    def login(self):
        if not self.data["password_hash"]:
            print("⚠ Password belum diatur. Mengizinkan akses...")
            return True

        print("=== LOGIN KE FOLDER LOCKER ===")
        pw = getpass.getpass("Masukkan Password: ")

        if self.hash(pw) == self.data["password_hash"]:
            print("✔ Login berhasil!")
            return True
        else:
            print("❌ Password salah!")
            return False

    def change_password(self):
        print("=== GANTI PASSWORD ===")
        old = getpass.getpass("Masukkan password lama: ")

        if self.hash(old) != self.data["password_hash"]:
            print("❌ Password lama salah!")
            return

        new = getpass.getpass("Password baru: ")
        rep = getpass.getpass("Ulangi password: ")

        if new != rep:
            print("❌ Password tidak cocok!")
            return

        self.data["password_hash"] = self.hash(new)
        self.save_data()
        print("✔ Password berhasil diganti!")

    # -----------------------------
    # LOCK SYSTEM
    # -----------------------------
    def lock_folder(self, path):
        path = Path(path)
        if not path.exists():
            print("❌ Folder tidak ditemukan!")
            return

        # Windows hidden + system attribute
        try:
            ctypes.windll.kernel32.SetFileAttributesW(str(path), 0x02 | 0x04)
            self.data["locked_folders"][str(path)] = True
            self.save_data()
            print(f"✔ Folder dikunci: {path}")
        except Exception as e:
            print(f"❌ Gagal mengunci folder: {e}")

    def unlock_folder(self, path):
        path = Path(path)
        if not path.exists():
            print("❌ Folder tidak ditemukan!")
            return

        try:
            ctypes.windll.kernel32.SetFileAttributesW(str(path), 0x80)
            self.data["locked_folders"].pop(str(path), None)
            self.save_data()
            print(f"✔ Folder dibuka: {path}")
        except Exception as e:
            print(f"❌ Gagal membuka folder: {e}")

    # -----------------------------
    # MENU
    # -----------------------------
    def menu(self):
        print("""
==================================================
        FOLDER LOCKER 
==================================================
[1] Kunci Folder
[2] Buka Folder
[3] Lihat Folder Terkunci
[4] Ganti Password
[0] Keluar
==================================================""")
        return input("Pilih menu: ").strip()

    def run(self):
        if not self.data["password_hash"]:
            self.setup_password()

        if not self.login():
            return

        while True:
            pilihan = self.menu()

            if pilihan == "1":
                fp = input("Masukkan path folder yang akan dikunci: ")
                self.lock_folder(fp)

            elif pilihan == "2":
                fp = input("Masukkan path folder yang akan dibuka: ")
                self.unlock_folder(fp)

            elif pilihan == "3":
                print("=== FOLDER TERKUNCI ===")
                if not self.data["locked_folders"]:
                    print("(Kosong)")
                else:
                    for f in self.data["locked_folders"]:
                        print(f"- {f}")
                print()

            elif pilihan == "4":
                self.change_password()

            elif pilihan == "0":
                print("Keluar...")
                break

            else:
                print("❌ Pilihan tidak valid!")


if __name__ == "__main__":
    app = FolderLocker()
    app.run()
