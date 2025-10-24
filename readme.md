1. Persyaratan Sistem:
Sebelum menjalankan proyek, pastikan sistem kamu memenuhi syarat berikut:

Python 3.9 – 3.12
(⚠️ Python 3.13 belum didukung mediapipe)
- python sudah terinstall
- Kamera aktif (webcam).
- Koneksi internet (hanya saat pertama kali menghasilkan suara dengan gTTS).
- Sistem operasi: Windows .

2. Buat virtual environment:
Disarankan untuk menggunakan virtual environment untuk mengelola dependensi proyek. Berikut cara membuatnya:
- "c" (terminal).
- "venv\Scripts\activate" (terminal).
- ulangi 2 syntax diatas setiap kali membuka project

3. Instal dependensi:
Setelah virtual environment aktif, instal semua dependensi yang diperlukan dengan perintah:
- "pip install opencv-python mediapipe pygame gTTS" (jika mediapipe gagal diinstal, gunakan Python versi 3.10 atau 3.11 (bukan 3.13)).
- "python -m pip install --upgrade pip"

4. Struktur Proyek:
HandGesture/
│
├── hand_gesture.py         # Program utama
├── venv/                   # Virtual environment
└── README.md               # Dokumentasi proyek

5. Menjalankan Program:
Setelah semua dependensi terinstal, jalankan program dengan perintah:
- "python hand_gesture.py" (di terminal).

6. Penggunaan:
- Pastikan kamera aktif dan posisi tangan dalam frame webcam.
- Program akan mendeteksi gestur tangan dan mengeluarkan suara sesuai gestur.
- Tekan 'q' di keyboard untuk keluar dari program.

7. Contoh Gestur yang Dikenali:
- gesture_text = "✊ Salam kenal!"
- gesture_text = "🤚 Halo!"
- gesture_text = "👍 Jempol ke atas"
- gesture_text = "☝️ Perkenalkan, nama saya (namamu)"
- gesture_text = "✌️ Saya dari Fakultas Teknik dan Ilmu Komputer"
- gesture_text = "👌 program studi informatika"
- gesture_text = "🤟 Hobi saya menggambar"
- gesture_text = "🖐️ Halo semuanya!"
- gesture_text = "🤘 Kelas king!"
- gesture_text = "✋🤚 Absolute Cinema"
- Bisa ditambahkan lagi di logika if else.

8. Cara Kerja Singkat:
- Kamera menangkap gambar real-time.
- OpenCV mengonversi warna BGR → RGB.
- MediaPipe Hands mendeteksi titik-titik tangan (landmarks).
- Logika Python menentukan pola jari (gesture).
- gTTS + pygame mengeluarkan suara Bahasa Indonesia.