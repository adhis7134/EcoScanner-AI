"""Mapping kelas deteksi TACO (dan fallback COCO demo) ke kategori Organik / Anorganik dan langkah mitigasi."""

from __future__ import annotations

from dataclasses import asdict, dataclass


ORGANIK = "Organik"
ANORGANIK = "Anorganik"

CATEGORY_COLORS = {
    ORGANIK: "#22c55e",
    ANORGANIK: "#f97316",
}


@dataclass(frozen=True)
class MitigationProfile:
    """Profil panduan mitigasi dan penanganan sampah."""

    bin_color: str
    bin_label: str
    bin_hex: str
    risk_level: str
    eco_action: str
    steps: tuple[str, ...]


MITIGATION_PROFILES: dict[str, MitigationProfile] = {
    "organic_food": MitigationProfile(
        bin_color="Hijau",
        bin_label="Tong Hijau (Organik)",
        bin_hex="#22c55e",
        risk_level="Aman",
        eco_action="Kompos, Eco-Enzyme, atau Pakan BSF",
        steps=(
            "Pisahkan sisa makanan dari pembungkus plastik, karet, tisu, atau tusuk gigi.",
            "Tiriskan kuah dan minyak berlebih agar tidak memicu bau busuk.",
            "Masukkan ke tong organik hijau untuk dijadikan kompos atau pakan maggot BSF.",
        ),
    ),
    "organic_garden": MitigationProfile(
        bin_color="Hijau",
        bin_label="Tong Hijau (Organik)",
        bin_hex="#22c55e",
        risk_level="Aman",
        eco_action="Kompos Coklat / Mulsa Tanaman",
        steps=(
            "Pastikan daun atau ranting terbebas dari sampah plastik dan kerikil.",
            "Cacah ranting berukuran besar supaya proses penguraian lebih cepat.",
            "Masukkan ke tong organik hijau atau olah menjadi kompos taman.",
        ),
    ),
    "plastic_bottle": MitigationProfile(
        bin_color="Kuning",
        bin_label="Tong Kuning (Plastik Daur Ulang)",
        bin_hex="#eab308",
        risk_level="Aman",
        eco_action="Bank Sampah / Daur Ulang PET & HDPE",
        steps=(
            "Kosongkan sisa cairan di dalam botol dan bilas singkat bila lengket.",
            "Lepaskan label bila mudah dilepas, lalu remukkan botol untuk menghemat ruang.",
            "Masukkan ke tong kuning daur ulang atau setor ke bank sampah.",
        ),
    ),
    "plastic_container": MitigationProfile(
        bin_color="Kuning",
        bin_label="Tong Kuning (Plastik Daur Ulang)",
        bin_hex="#eab308",
        risk_level="Aman",
        eco_action="Daur Ulang Wadah Plastik / Pakai Ulang",
        steps=(
            "Bersihkan sisa makanan, saus, atau minuman agar tidak mengontaminasi wadah lain.",
            "Keringkan wadah dengan cepat supaya tidak berjamur atau berbau.",
            "Gunakan kembali bila masih layak (seperti Tupperware), atau masukkan ke tong kuning.",
        ),
    ),
    "plastic_bag_film": MitigationProfile(
        bin_color="Kuning",
        bin_label="Tong Kuning / Ecobrick",
        bin_hex="#eab308",
        risk_level="Aman",
        eco_action="Ecobrick atau Daur Ulang Plastik Fleksibel",
        steps=(
            "Pastikan kantong/kemasan bersih dan kering dari sisa makanan maupun cairan.",
            "Gunting cincin kemasan (six-pack rings) agar tidak melilit satwa, lalu lipat ringkas.",
            "Kumpulkan untuk ecobrick/daur ulang plastik, atau buang ke residu jika kotor berminyak.",
        ),
    ),
    "styrofoam": MitigationProfile(
        bin_color="Abu-abu",
        bin_label="Tong Abu-abu (Residu / EPS Khusus)",
        bin_hex="#64748b",
        risk_level="Perlu Kehati-hatian",
        eco_action="Kurangi Pemakaian & Hindari Pembakaran",
        steps=(
            "Bersihkan sisa makanan atau minyak yang menempel pada permukaan styrofoam.",
            "JANGAN membakar styrofoam karena menghasilkan gas beracun berbahaya.",
            "Buang ke tong residu (abu-abu) dalam kantong terikat, atau setor ke fasilitas daur ulang EPS.",
        ),
    ),
    "cardboard": MitigationProfile(
        bin_color="Biru",
        bin_label="Tong Biru (Kertas & Kardus)",
        bin_hex="#3b82f6",
        risk_level="Aman",
        eco_action="Daur Ulang Bubur Kertas / Pengepul Kardus",
        steps=(
            "Keluarkan seluruh isi dan lepaskan selotip, lakban plastik, atau staples.",
            "Lipat dan pipihkan kardus/karton agar tidak memakan banyak ruang.",
            "Jaga tetap kering lalu masukkan ke tong biru atau salurkan ke bank sampah.",
        ),
    ),
    "paper_soiled": MitigationProfile(
        bin_color="Biru",
        bin_label="Tong Biru / Pisah Bagian Berminyak",
        bin_hex="#3b82f6",
        risk_level="Aman",
        eco_action="Daur Ulang Kemasan Karton Bersih",
        steps=(
            "Untuk karton minuman (Tetra Pak): kosongkan, bilas bagian dalam, lalu pipihkan.",
            "Untuk kotak pizza/makanan: sobek bagian bersih ke tong biru, bagian berminyak ke organik/residu.",
            "Hindari mencampur karton bersih dengan sampah basah.",
        ),
    ),
    "paper_clean": MitigationProfile(
        bin_color="Biru",
        bin_label="Tong Biru (Kertas)",
        bin_hex="#3b82f6",
        risk_level="Aman",
        eco_action="Daur Ulang Kertas",
        steps=(
            "Pisahkan kertas dari klip logam, plastik laminasi, atau pembungkus plastik.",
            "Pastikan kertas dalam kondisi kering dan tidak terkena minyak.",
            "Tumpuk rapi ke tong biru atau bank sampah untuk didaur ulang.",
        ),
    ),
    "paper_tissue": MitigationProfile(
        bin_color="Abu-abu",
        bin_label="Tong Abu-abu (Residu)",
        bin_hex="#64748b",
        risk_level="Aman",
        eco_action="Pembuangan Residu Higienis",
        steps=(
            "Jangan mencampur tisu bekas pakai ke tong daur ulang kertas karena seratnya terlalu pendek.",
            "Bila bebas bahan kimia/minyak berat, tisu polos dapat dikomposkan dalam jumlah kecil.",
            "Jika kotor/higienis, buang ke tempat sampah residu tertutup.",
        ),
    ),
    "glass_intact": MitigationProfile(
        bin_color="Kuning",
        bin_label="Tong Kuning / Wadah Kaca",
        bin_hex="#eab308",
        risk_level="Perlu Kehati-hatian",
        eco_action="Daur Ulang Kaca / Pakai Ulang Toples",
        steps=(
            "Kosongkan isi, bilas botol/toples kaca, lalu pisahkan tutup logam atau plastiknya.",
            "Letakkan dengan hati-hati agar wadah tidak pecah selama pengangkutan.",
            "Salurkan ke bank sampah atau tong khusus kaca.",
        ),
    ),
    "broken_glass": MitigationProfile(
        bin_color="Abu-abu",
        bin_label="Wadah Tertutup (Benda Tajam)",
        bin_hex="#ef4444",
        risk_level="Tajam / Pecah",
        eco_action="Pengamanan Khusus Petugas Kebersihan",
        steps=(
            "JANGAN menyentuh pecahan kaca dengan tangan kosong; gunakan sapu, pengki, atau sarung tangan tebal.",
            "Bungkus pecahan rapat dengan kardus berlapis atau koran tebal lalu rekatkan dengan lakban.",
            "Beri tulisan 'HATI-HATI PECAHAN KACA' di luar bungkusan sebelum dibuang ke residu.",
        ),
    ),
    "metal_can": MitigationProfile(
        bin_color="Kuning",
        bin_label="Tong Kuning (Logam & Kaleng)",
        bin_hex="#eab308",
        risk_level="Perlu Kehati-hatian",
        eco_action="Peleburan & Daur Ulang Logam",
        steps=(
            "Kosongkan isi dan bilas kaleng dari sisa makanan atau minuman manis.",
            "Waspadai tepi kaleng terbuka atau benda logam tajam agar tidak melukai tangan.",
            "Pipihkan jika aman lalu masukkan ke tong kuning atau bank sampah logam.",
        ),
    ),
    "metal_foil": MitigationProfile(
        bin_color="Kuning",
        bin_label="Tong Kuning (Aluminium)",
        bin_hex="#eab308",
        risk_level="Aman",
        eco_action="Daur Ulang Aluminium",
        steps=(
            "Bersihkan sisa makanan dari aluminium foil; untuk blister obat, pastikan tidak ada sisa pil.",
            "Kepalkan aluminium foil bersih menjadi bola agar lebih mudah tersortir di fasilitas daur ulang.",
            "Masukkan ke wadah logam/anorganik daur ulang.",
        ),
    ),
    "battery_ewaste": MitigationProfile(
        bin_color="Merah",
        bin_label="Tong Merah (Limbah B3 / E-Waste)",
        bin_hex="#ef4444",
        risk_level="Berbahaya / B3",
        eco_action="Dropbox E-Waste & Pengolahan B3 Resmi",
        steps=(
            "JANGAN dibuang ke tong sampah biasa atau dibakar karena mengandung logam berat beracun.",
            "Tutup kedua kutub baterai dengan selotip/isolasi listrik untuk mencegah korsleting dan percikan api.",
            "Simpan di wadah kering tertutup dan serahkan ke dropbox E-Waste atau pengumpul B3.",
        ),
    ),
    "cigarette": MitigationProfile(
        bin_color="Merah",
        bin_label="Tong Merah / Wadah Puntung B3",
        bin_hex="#ef4444",
        risk_level="Berbahaya / B3",
        eco_action="Pencegahan Kebakaran & Pencemaran Mikroplastik",
        steps=(
            "Pastikan bara rokok padam 100% (celupkan sedikit air atau tekan di asbak logam) untuk mencegah kebakaran.",
            "JANGAN dibuang ke kompos/organik karena filter mengandung plastik selulosa asetat dan racun nikotin.",
            "Buang ke wadah tertutup khusus puntung atau tempat sampah residu/B3.",
        ),
    ),
    "aerosol": MitigationProfile(
        bin_color="Merah",
        bin_label="Tong Merah (Kaleng Bertekanan B3)",
        bin_hex="#ef4444",
        risk_level="Berbahaya / B3",
        eco_action="Penanganan Limbah Bertekanan B3",
        steps=(
            "JANGAN melubangi, meremukkan, atau membakar kaleng aerosol karena berisiko meledak.",
            "Pastikan isi dan tekanan katup sudah habis di ruang terbuka berventilasi baik.",
            "Pisahkan ke tempat sampah B3 (merah) dan jangan dicampur sampah rumah tangga biasa.",
        ),
    ),
    "residue_general": MitigationProfile(
        bin_color="Abu-abu",
        bin_label="Tong Abu-abu (Residu / Cek Layak Pakai)",
        bin_hex="#64748b",
        risk_level="Aman",
        eco_action="Donasi / Perbaikan / Residu Terkelola",
        steps=(
            "Periksa apakah barang (misalnya sepatu, tas, tali) masih layak pakai untuk didonasikan atau diperbaiki.",
            "Bersihkan kotoran atau lumpur besar agar tidak memicu bau.",
            "Jika sudah rusak total, buang ke tempat sampah residu (abu-abu).",
        ),
    ),
}

SUBCATEGORY_DEFAULT_PROFILE = {
    "Sisa Makanan & Organik": "organic_food",
    "Plastik & Styrofoam": "plastic_bag_film",
    "Kertas & Kardus": "paper_clean",
    "Kaca & Logam": "metal_can",
    "B3 (Berbahaya)": "battery_ewaste",
    "Residu & Lainnya": "residue_general",
}

# Kelas COCO non-sampah yang diabaikan saat mode demo (yolov8n.pt) agar webcam tidak mengklasifikasikan manusia/ruangan sebagai sampah.
DEMO_IGNORED_CLASSES = frozenset(
    {
        "person",
        "bicycle",
        "car",
        "motorcycle",
        "airplane",
        "bus",
        "train",
        "truck",
        "boat",
        "traffic light",
        "fire hydrant",
        "stop sign",
        "parking meter",
        "bench",
        "bird",
        "cat",
        "dog",
        "horse",
        "sheep",
        "cow",
        "elephant",
        "bear",
        "zebra",
        "giraffe",
        "chair",
        "couch",
        "potted plant",
        "bed",
        "dining table",
        "toilet",
        "tv",
        "sink",
        "refrigerator",
        "clock",
    }
)


@dataclass(frozen=True)
class WasteInfo:
    """Informasi lengkap hasil pemetaan kelas sampah beserta langkah mitigasi."""

    raw_label: str
    label_id: str
    category: str
    sub_category: str
    color: str
    tip: str
    bin_color: str
    bin_label: str
    bin_hex: str
    risk_level: str
    eco_action: str
    mitigation_steps: list[str]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _entry(
    label_id: str,
    category: str,
    sub_category: str,
    profile_key: str,
) -> tuple[str, str, str, str]:
    return (label_id, category, sub_category, profile_key)


# Peta lengkap 60 kelas resmi dataset TACO (termasuk variasi penulisan)
TACO_CLASS_MAP: dict[str, tuple[str, str, str, str]] = {
    # Organik
    "food waste": _entry("Sisa Makanan", ORGANIK, "Sisa Makanan & Organik", "organic_food"),
    "daun": _entry("Daun Kering / Basah", ORGANIK, "Sisa Makanan & Organik", "organic_garden"),
    "ranting": _entry("Ranting Pohon", ORGANIK, "Sisa Makanan & Organik", "organic_garden"),
    "leaf": _entry("Daun", ORGANIK, "Sisa Makanan & Organik", "organic_garden"),
    "leaves": _entry("Dedaunan", ORGANIK, "Sisa Makanan & Organik", "organic_garden"),
    "twig": _entry("Ranting", ORGANIK, "Sisa Makanan & Organik", "organic_garden"),
    # Anorganik - Plastik & Styrofoam
    "clear plastic bottle": _entry("Botol Plastik Bening", ANORGANIK, "Plastik & Styrofoam", "plastic_bottle"),
    "other plastic bottle": _entry("Botol Plastik Lainnya", ANORGANIK, "Plastik & Styrofoam", "plastic_bottle"),
    "plastic bottle cap": _entry("Tutup Botol Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "disposable plastic cup": _entry("Gelas Plastik Sekali Pakai", ANORGANIK, "Plastik & Styrofoam", "plastic_container"),
    "other plastic cup": _entry("Gelas Plastik Lainnya", ANORGANIK, "Plastik & Styrofoam", "plastic_container"),
    "foam cup": _entry("Gelas Styrofoam / Busa", ANORGANIK, "Plastik & Styrofoam", "styrofoam"),
    "plastic lid": _entry("Tutup Wadah Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "other plastic": _entry("Plastik Lainnya", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "plastic film": _entry("Lapisan Film Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "six pack rings": _entry("Cincin Plastik Kemasan", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "garbage bag": _entry("Kantong Sampah Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "other plastic wrapper": _entry("Pembungkus Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "single-use carrier bag": _entry("Kantong Kresek Sekali Pakai", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "polypropylene bag": _entry("Kantong Plastik PP / Karung", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "crisp packet": _entry("Bungkus Keripik / Snack", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "spread tub": _entry("Wadah Plastik Olesan", ANORGANIK, "Plastik & Styrofoam", "plastic_container"),
    "tupperware": _entry("Wadah Plastik Tupperware", ANORGANIK, "Plastik & Styrofoam", "plastic_container"),
    "disposable food container": _entry("Wadah Makanan Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_container"),
    "foam food container": _entry("Wadah Makanan Styrofoam", ANORGANIK, "Plastik & Styrofoam", "styrofoam"),
    "other plastic container": _entry("Kontainer Plastik Lainnya", ANORGANIK, "Plastik & Styrofoam", "plastic_container"),
    "plastic glooves": _entry("Sarung Tangan Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "plastic gloves": _entry("Sarung Tangan Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "plastic utensils": _entry("Alat Makan Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "squeezable tube": _entry("Kemasan Tube Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_container"),
    "plastic straw": _entry("Sedotan Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "styrofoam piece": _entry("Potongan Styrofoam", ANORGANIK, "Plastik & Styrofoam", "styrofoam"),
    "plastified paper bag": _entry("Kantong Kertas Berlapis Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    "carded blister pack": _entry("Kemasan Blister Plastik-Kertas", ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film"),
    # Anorganik - Kertas & Kardus
    "toilet tube": _entry("Gulungan Karton Tisu", ANORGANIK, "Kertas & Kardus", "cardboard"),
    "other carton": _entry("Karton Lainnya", ANORGANIK, "Kertas & Kardus", "cardboard"),
    "egg carton": _entry("Wadah Karton Telur", ANORGANIK, "Kertas & Kardus", "cardboard"),
    "drink carton": _entry("Kemasan Karton Minuman", ANORGANIK, "Kertas & Kardus", "paper_soiled"),
    "corrugated carton": _entry("Kardus Bergelombang", ANORGANIK, "Kertas & Kardus", "cardboard"),
    "meal carton": _entry("Karton Kemasan Makanan", ANORGANIK, "Kertas & Kardus", "paper_soiled"),
    "pizza box": _entry("Kotak Kardus Pizza", ANORGANIK, "Kertas & Kardus", "paper_soiled"),
    "paper cup": _entry("Gelas Kertas", ANORGANIK, "Kertas & Kardus", "paper_soiled"),
    "magazine paper": _entry("Kertas Majalah", ANORGANIK, "Kertas & Kardus", "paper_clean"),
    "tissues": _entry("Kertas Tisu", ANORGANIK, "Kertas & Kardus", "paper_tissue"),
    "wrapping paper": _entry("Kertas Pembungkus", ANORGANIK, "Kertas & Kardus", "paper_clean"),
    "normal paper": _entry("Kertas Biasa", ANORGANIK, "Kertas & Kardus", "paper_clean"),
    "paper bag": _entry("Kantong Kertas", ANORGANIK, "Kertas & Kardus", "paper_clean"),
    "paper straw": _entry("Sedotan Kertas", ANORGANIK, "Kertas & Kardus", "paper_tissue"),
    # Anorganik - Kaca & Logam
    "aluminium foil": _entry("Aluminium Foil", ANORGANIK, "Kaca & Logam", "metal_foil"),
    "aluminium blister pack": _entry("Kemasan Obat Aluminium", ANORGANIK, "Kaca & Logam", "metal_foil"),
    "glass bottle": _entry("Botol Kaca", ANORGANIK, "Kaca & Logam", "glass_intact"),
    "broken glass": _entry("Pecahan Kaca", ANORGANIK, "Kaca & Logam", "broken_glass"),
    "glass cup": _entry("Gelas Kaca", ANORGANIK, "Kaca & Logam", "glass_intact"),
    "glass jar": _entry("Toples Kaca", ANORGANIK, "Kaca & Logam", "glass_intact"),
    "metal bottle cap": _entry("Tutup Botol Logam", ANORGANIK, "Kaca & Logam", "metal_can"),
    "metal lid": _entry("Tutup Toples Logam", ANORGANIK, "Kaca & Logam", "metal_can"),
    "food can": _entry("Kaleng Makanan", ANORGANIK, "Kaca & Logam", "metal_can"),
    "drink can": _entry("Kaleng Minuman", ANORGANIK, "Kaca & Logam", "metal_can"),
    "pop tab": _entry("Pembuka Kaleng Logam", ANORGANIK, "Kaca & Logam", "metal_can"),
    "scrap metal": _entry("Logam Bekas", ANORGANIK, "Kaca & Logam", "metal_can"),
    # Anorganik - B3 (Bahan Berbahaya & Beracun)
    "battery": _entry("Baterai Bekas", ANORGANIK, "B3 (Berbahaya)", "battery_ewaste"),
    "cigarette": _entry("Puntung Rokok", ANORGANIK, "B3 (Berbahaya)", "cigarette"),
    "aerosol": _entry("Kaleng Aerosol / Semprotan", ANORGANIK, "B3 (Berbahaya)", "aerosol"),
    # Anorganik - Residu & Lainnya
    "rope": _entry("Tali Bekas", ANORGANIK, "Residu & Lainnya", "residue_general"),
    "shoe": _entry("Sepatu Bekas", ANORGANIK, "Residu & Lainnya", "residue_general"),
    "unlabeled litter": _entry("Sampah Tidak Terlabel", ANORGANIK, "Residu & Lainnya", "residue_general"),
}

# Peta objek COCO untuk mode Demo ketika best_sampah_komprehensif.pt belum tersedia
COCO_DEMO_MAP: dict[str, tuple[str, str, str, str]] = {
    "banana": _entry("Pisang / Kulit Buah", ORGANIK, "Sisa Makanan & Organik", "organic_food"),
    "apple": _entry("Apel / Sisa Buah", ORGANIK, "Sisa Makanan & Organik", "organic_food"),
    "orange": _entry("Jeruk / Kulit Jeruk", ORGANIK, "Sisa Makanan & Organik", "organic_food"),
    "broccoli": _entry("Brokoli / Sisa Sayur", ORGANIK, "Sisa Makanan & Organik", "organic_food"),
    "carrot": _entry("Wortel / Sisa Sayur", ORGANIK, "Sisa Makanan & Organik", "organic_food"),
    "sandwich": _entry("Sisa Roti / Sandwich", ORGANIK, "Sisa Makanan & Organik", "organic_food"),
    "hot dog": _entry("Sisa Makanan", ORGANIK, "Sisa Makanan & Organik", "organic_food"),
    "pizza": _entry("Sisa Pizza", ORGANIK, "Sisa Makanan & Organik", "organic_food"),
    "donut": _entry("Sisa Kue / Donat", ORGANIK, "Sisa Makanan & Organik", "organic_food"),
    "cake": _entry("Sisa Kue", ORGANIK, "Sisa Makanan & Organik", "organic_food"),
    "bottle": _entry("Botol (Plastik / Kaca)", ANORGANIK, "Plastik & Styrofoam", "plastic_bottle"),
    "cup": _entry("Gelas / Cangkir", ANORGANIK, "Plastik & Styrofoam", "plastic_container"),
    "wine glass": _entry("Gelas Kaca", ANORGANIK, "Kaca & Logam", "glass_intact"),
    "fork": _entry("Garpu", ANORGANIK, "Kaca & Logam", "metal_can"),
    "knife": _entry("Pisau", ANORGANIK, "Kaca & Logam", "metal_can"),
    "spoon": _entry("Sendok", ANORGANIK, "Kaca & Logam", "metal_can"),
    "bowl": _entry("Mangkuk", ANORGANIK, "Plastik & Styrofoam", "plastic_container"),
    "vase": _entry("Vas Kaca / Keramik", ANORGANIK, "Kaca & Logam", "glass_intact"),
    "scissors": _entry("Gunting Logam", ANORGANIK, "Kaca & Logam", "metal_can"),
    "book": _entry("Buku / Kertas", ANORGANIK, "Kertas & Kardus", "paper_clean"),
    "toothbrush": _entry("Sikat Gigi Plastik", ANORGANIK, "Plastik & Styrofoam", "plastic_container"),
    "cell phone": _entry("Ponsel / Limbah Elektronik", ANORGANIK, "B3 (Berbahaya)", "battery_ewaste"),
    "remote": _entry("Remote / Elektronik", ANORGANIK, "B3 (Berbahaya)", "battery_ewaste"),
    "laptop": _entry("Laptop / Elektronik", ANORGANIK, "B3 (Berbahaya)", "battery_ewaste"),
    "mouse": _entry("Mouse / Elektronik", ANORGANIK, "B3 (Berbahaya)", "battery_ewaste"),
    "keyboard": _entry("Keyboard / Elektronik", ANORGANIK, "B3 (Berbahaya)", "battery_ewaste"),
    "backpack": _entry("Tas Bekas", ANORGANIK, "Residu & Lainnya", "residue_general"),
    "handbag": _entry("Tas Tangan", ANORGANIK, "Residu & Lainnya", "residue_general"),
    "suitcase": _entry("Koper", ANORGANIK, "Residu & Lainnya", "residue_general"),
    "umbrella": _entry("Payung", ANORGANIK, "Residu & Lainnya", "residue_general"),
    "hair drier": _entry("Pengering Rambut / Elektronik", ANORGANIK, "B3 (Berbahaya)", "battery_ewaste"),
    "teddy bear": _entry("Boneka Kain", ANORGANIK, "Residu & Lainnya", "residue_general"),
    "sports ball": _entry("Bola Plastik / Karet", ANORGANIK, "Residu & Lainnya", "residue_general"),
}


def should_ignore_demo_label(raw_label: str, include_non_waste: bool = False) -> bool:
    """Abai kelas non-sampah bawaan COCO saat mode demo kecuali diminta tampil."""
    if include_non_waste:
        return False
    return raw_label.strip().lower() in DEMO_IGNORED_CLASSES


def _infer_by_keywords(raw_label: str) -> tuple[str, str, str, str]:
    normalized = raw_label.strip().lower()
    organic_keywords = ("food", "organik", "organic", "leaf", "leaves", "daun", "twig", "ranting", "fruit", "buah", "vegetable", "sayur", "compost")
    if any(k in normalized for k in organic_keywords):
        profile = "organic_garden" if any(k in normalized for k in ("leaf", "leaves", "daun", "twig", "ranting")) else "organic_food"
        return _entry(raw_label.title(), ORGANIK, "Sisa Makanan & Organik", profile)

    if any(k in normalized for k in ("cigarette", "rokok")):
        return _entry(raw_label.title(), ANORGANIK, "B3 (Berbahaya)", "cigarette")
    if any(k in normalized for k in ("aerosol", "spray")):
        return _entry(raw_label.title(), ANORGANIK, "B3 (Berbahaya)", "aerosol")
    if any(k in normalized for k in ("battery", "baterai", "electronic", "toxic", "b3")):
        return _entry(raw_label.title(), ANORGANIK, "B3 (Berbahaya)", "battery_ewaste")

    if any(k in normalized for k in ("carton", "kardus", "box")):
        return _entry(raw_label.title(), ANORGANIK, "Kertas & Kardus", "cardboard")
    if any(k in normalized for k in ("paper", "kertas", "tissue")):
        return _entry(raw_label.title(), ANORGANIK, "Kertas & Kardus", "paper_clean")

    if any(k in normalized for k in ("broken glass", "pecahan kaca")):
        return _entry(raw_label.title(), ANORGANIK, "Kaca & Logam", "broken_glass")
    if any(k in normalized for k in ("glass", "kaca", "jar")):
        return _entry(raw_label.title(), ANORGANIK, "Kaca & Logam", "glass_intact")
    if any(k in normalized for k in ("metal", "logam", "aluminium", "aluminum", "can", "kaleng", "foil")):
        return _entry(raw_label.title(), ANORGANIK, "Kaca & Logam", "metal_can")

    if any(k in normalized for k in ("styrofoam", "foam")):
        return _entry(raw_label.title(), ANORGANIK, "Plastik & Styrofoam", "styrofoam")
    if any(k in normalized for k in ("bottle", "botol")):
        return _entry(raw_label.title(), ANORGANIK, "Plastik & Styrofoam", "plastic_bottle")
    if any(k in normalized for k in ("plastic", "plastik", "wrapper", "bag", "cup", "straw", "lid", "tub")):
        return _entry(raw_label.title(), ANORGANIK, "Plastik & Styrofoam", "plastic_bag_film")

    return _entry(raw_label.title(), ANORGANIK, "Residu & Lainnya", "residue_general")


def classify_waste_label(raw_label: str, model_mode: str = "taco") -> WasteInfo:
    """Memetakan nama kelas deteksi YOLO ke kategori Organik / Anorganik dan langkah mitigasi."""
    key = raw_label.strip().lower()

    if key in TACO_CLASS_MAP:
        label_id, category, sub_category, profile_key = TACO_CLASS_MAP[key]
    elif model_mode == "demo" and key in COCO_DEMO_MAP:
        label_id, category, sub_category, profile_key = COCO_DEMO_MAP[key]
    elif key in COCO_DEMO_MAP:
        label_id, category, sub_category, profile_key = COCO_DEMO_MAP[key]
    else:
        label_id, category, sub_category, profile_key = _infer_by_keywords(raw_label)

    profile = MITIGATION_PROFILES.get(
        profile_key,
        MITIGATION_PROFILES[SUBCATEGORY_DEFAULT_PROFILE[sub_category]],
    )

    return WasteInfo(
        raw_label=raw_label,
        label_id=label_id,
        category=category,
        sub_category=sub_category,
        color=CATEGORY_COLORS[category],
        tip=profile.steps[0],
        bin_color=profile.bin_color,
        bin_label=profile.bin_label,
        bin_hex=profile.bin_hex,
        risk_level=profile.risk_level,
        eco_action=profile.eco_action,
        mitigation_steps=list(profile.steps),
    )


def get_supported_taxonomy() -> dict[str, list[dict[str, str]]]:
    """Mengembalikan daftar kategori Organik & Anorganik yang didukung untuk referensi UI/API."""
    grouped: dict[str, list[dict[str, str]]] = {ORGANIK: [], ANORGANIK: []}
    seen_labels: set[str] = set()
    for raw_name, (label_id, category, sub_category, profile_key) in TACO_CLASS_MAP.items():
        if label_id in seen_labels:
            continue
        seen_labels.add(label_id)
        profile = MITIGATION_PROFILES[profile_key]
        grouped[category].append(
            {
                "raw_label": raw_name,
                "label_id": label_id,
                "sub_category": sub_category,
                "color": CATEGORY_COLORS[category],
                "bin_label": profile.bin_label,
                "risk_level": profile.risk_level,
            }
        )
    return grouped
