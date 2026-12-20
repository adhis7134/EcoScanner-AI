# Direktori Model AI (`models/`)

Letakkan file bobot model hasil training TACO Anda di folder ini dengan nama:

```text
models/best_sampah_komprehensif.pt
```

## Mode Operasi Otomatis
1. **Mode Produksi (Model TACO 59 Kelas):**
   Jika file `models/best_sampah_komprehensif.pt` ditemukan (atau path lain yang diatur lewat environment variable `MODEL_PATH`), aplikasi Flask akan otomatis memuat model tersebut dan memetakan seluruh 59/60 kelas TACO ke kategori **Organik** dan **Anorganik**.

2. **Mode Demo / Fallback (`yolov8n.pt`):**
   Jika `best_sampah_komprehensif.pt` belum tersedia, aplikasi tetap dapat dijalankan dan diuji menggunakan model standar `yolov8n.pt` untuk memvalidasi kamera real-time, bounding box, upload gambar, dan UI dinamis.

Untuk melatih model TACO menggunakan Google Colab GPU T4 (100 epoch sesuai paper), silakan buka notebook:
`training/EcoScanner_Train_TACO_Colab.ipynb`
