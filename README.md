# EcoScanner AI — Website Deteksi Sampah Organik & Anorganik

Implementasi aplikasi web **EcoScanner AI** berbasis **YOLOv8 + Flask + JavaScript** untuk mendeteksi dan mengklasifikasikan sampah **Organik** dan **Anorganik** secara *real-time* (*hands-free*) maupun lewat unggah gambar.

## Fitur Utama
- **Kamera Live Hands-Free (`scanner.js`):** Mengirim frame secara asinkron ke backend Flask tanpa perlu menekan tombol capture berulang.
- **Ganti Kamera Depan / Belakang & Mirror:** Mendukung webcam laptop maupun kamera belakang/depan smartphone.
- **Upload Gambar (Drag & Drop):** Uji deteksi pada gambar lokal kapan saja.
- **Bounding Box & Tema Warna Dinamis:** Otomatis menampilkan warna **Hijau** untuk **Organik** dan **Oranye** untuk **Anorganik**, lengkap dengan label spesifik, sub-kategori, confidence score, dan saran pemilahan.
- **Confidence Threshold Slider:** Mengatur sensitivitas deteksi secara langsung (default `0.20`, rentang `0.10 - 0.90`).
- **Statistik Sesi & Riwayat + Export CSV:** Menghitung jumlah sampah Organik, Anorganik, breakdown sub-kategori, dan mengekspor log ke CSV.
- **Fallback Mode Demo Otomatis:** Jika `models/best_sampah_komprehensif.pt` belum ada, aplikasi otomatis berjalan dalam mode demo menggunakan `yolov8n.pt`.
- **Siap Deploy ke Hugging Face Spaces:** Tersedia `Dockerfile` pada port `7860`.

## Struktur Project
```text
ecoscanner-ai/
├── app.py                                 # Backend Flask (port 7860)
├── src/
│   ├── detector.py                        # Wrapper YOLOv8 & loader model otomatis
│   └── waste_classifier.py                # Pemetaan 59+ kelas TACO & fallback COCO
├── static/
│   ├── css/style.css                      # UI responsif & tema dinamis Organik/Anorganik
│   └── js/scanner.js                      # Loop kamera hands-free, canvas, upload, statistik
├── templates/index.html                   # Halaman utama EcoScanner AI
├── training/
│   ├── prepare_taco.py                    # Unduh & konversi dataset TACO -> format YOLO
│   ├── train_yolov8.py                    # Training YOLOv8n (100 epoch)
│   └── EcoScanner_Train_TACO_Colab.ipynb  # Notebook siap jalan di Google Colab GPU T4
├── tests/test_app.py                      # Pengujian otomatis backend & API
├── models/                                # Letakkan best_sampah_komprehensif.pt di sini
├── Dockerfile                             # Konfigurasi container port 7860
└── requirements.txt
```

## Cara Menjalankan di Laptop (VS Code)
1. Buka folder `ecoscanner-ai` di **VS Code**.
2. Aktifkan virtual environment `.venv`:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
3. Jalankan server Flask:
   ```powershell
   python app.py
   ```
4. Buka browser dan akses:
   `http://localhost:7860`

## Melatih Model TACO (`best_sampah_komprehensif.pt`)
Karena belum ada file model hasil training TACO, Anda dapat melatihnya secara gratis dengan GPU T4 di Google Colab:
1. Buka [training/EcoScanner_Train_TACO_Colab.ipynb](training/EcoScanner_Train_TACO_Colab.ipynb) di Google Colab.
2. Pilih **Runtime → Change runtime type → T4 GPU**, lalu jalankan seluruh sel (100 epoch).
3. Unduh file `best_sampah_komprehensif.pt` hasil training dan simpan ke:
   `models/best_sampah_komprehensif.pt`
4. Restart `python app.py` — aplikasi akan otomatis beralih dari **Mode Demo** ke **Model TACO 59 Kelas**.

## Menjalankan Pengujian
```powershell
.\.venv\Scripts\pytest -v
```
