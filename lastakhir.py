import streamlit as st
import sqlite3
import cv2
import numpy as np
from PIL import Image

# ==============================================================================
# CONFIG & DATABASE CONFIGURATION
# ==============================================================================
st.set_page_config(page_title="Logistik Hortikultura", page_icon="🌽", layout="centered")

DB_LOGIN_PATH = "manajemen_akses.db"
DB_ANALISIS_PATH = "logistik_hortikultura.db"

# Menjamin tabel database terbentuk otomatis saat pertama kali aplikasi dijalankan
def inisialisasi_tabel_db():
    # Database Akses Pengguna
    conn = sqlite3.connect(DB_LOGIN_PATH)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS data_pengguna 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT, password TEXT)''')
    conn.commit()
    conn.close()

    # Database Hasil Analisis Logistik
    conn = sqlite3.connect(DB_ANALISIS_PATH)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS riwayat_pindai 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, komoditas TEXT, kondisi TEXT, sisa_segar TEXT, suhu_simpan TEXT)''')
    conn.commit()
    conn.close()

inisialisasi_tabel_db()

# ==============================================================================
# LOGIKA PROSES OPENCV (Diadaptasi untuk lingkungan Web/Mobile)
# ==============================================================================
def rekomendasi_suhu(jenis):
    if jenis == "Wortel": return "0 - 4 °C"
    elif jenis == "Cabai": return "7 - 10 °C"
    elif jenis == "Brokoli": return "0 - 2 °C"
    return "-"

def cek_kondisi_mobile_desktop(img_np, jenis):
    # Mengonversi format gambar dari Pillow (RGB) ke format OpenCV (BGR)
    img = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    
    # Gaussian Blur & Konversi HSV ke seluruh gambar area tangkapan
    hsv = cv2.cvtColor(cv2.GaussianBlur(img, (5, 5), 0), cv2.COLOR_BGR2HSV)
    
    mask_orange = cv2.inRange(hsv, np.array([4, 65, 45]), np.array([22, 255, 255]))
    mask_red = cv2.bitwise_or(
        cv2.inRange(hsv, np.array([0, 100, 100]), np.array([10, 255, 255])),
        cv2.inRange(hsv, np.array([170, 100, 100]), np.array([180, 255, 255]))
    )
    mask_green = cv2.inRange(hsv, np.array([35, 45, 35]), np.array([85, 255, 255]))
    
    total_pixel = img.shape[0] * img.shape[1]
    pct_orange = (cv2.countNonZero(mask_orange) / total_pixel) * 100
    pct_red = (cv2.countNonZero(mask_red) / total_pixel) * 100
    pct_green = (cv2.countNonZero(mask_green) / total_pixel) * 100

    if max(pct_orange, pct_red, pct_green) < 2:
        return "Error", "Objek bukan sayuran yang dikenali.", -1

    d = {"Wortel": pct_orange, "Cabai": pct_red, "Brokoli": pct_green}
    warna_dominan = max(d, key=d.get)

    if jenis != warna_dominan:
        return "Error", f"Salah komoditas! Terdeteksi {warna_dominan}, bukan {jenis}.", -1

    mask_clean = mask_orange if jenis == "Wortel" else (mask_red if jenis == "Cabai" else mask_green)
    
    damage_pct = (cv2.countNonZero(cv2.bitwise_and(cv2.inRange(hsv, np.array([0,0,0]), np.array([180,255,70])), mask_clean)) / cv2.countNonZero(mask_clean)) * 100
    yellow_pct = (cv2.countNonZero(cv2.bitwise_and(cv2.inRange(hsv, np.array([18,40,40]), np.array([40,255,255])), mask_clean)) / cv2.countNonZero(mask_clean)) * 100
    mean_sat = np.mean(hsv[:,:,1])

    score = 0
    if damage_pct > 10: score += 4
    elif damage_pct > 3: score += 2
    if jenis in ["Brokoli", "Cabai"] and yellow_pct > 15: score += 2
    if mean_sat < 60: score += 2
    elif mean_sat < 90: score += 1

    if score >= 4: status, sisa = "BUSUK / RUSAK", 0
    elif score >= 2: status, sisa = "Kurang Segar", 2
    else: status, sisa = "Segar & Alami", 4

    return jenis, status, sisa

# ==============================================================================
# SISTEM KONTROL HALAMAN INTERFACE (MULTIDEVICE RESPONSIVE)
# ==============================================================================

# Membuat state persistent login agar status user tidak hilang saat navigasi halaman
if "is_logged_in" not in st.session_state:
    st.session_state.is_logged_in = False

# ----------------- HALAMAN UTAMA (SETELAH BERHASIL LOGIN) -----------------
if st.session_state.is_logged_in:
    st.title("🌽 Optimalisasi Logistik Hortikultura")
    st.caption("Sistem Pemantauan Distribusi & Kualitas Sayuran")
    
    # Tombol Keluar Sistem di sidebar penjelajah
    if st.sidebar.button("Keluar Aplikasi 🚪"):
        st.session_state.is_logged_in = False
        st.rerun()
        
    # Navigasi tab interaktif, memisahkan Scanner dan Viewer Database
    tab_scanner, tab_database = st.tabs(["📸 Scanner Komoditas", "📊 Riwayat Hasil DB"])
    
    with tab_scanner:
        st.subheader("Panel Deteksi")
        komoditas_pilihan = st.selectbox("Pilih Komoditas Target", ["Wortel", "Cabai", "Brokoli"])
        
        metode_input = st.radio("Pilih Metode Ambil Gambar:", ["Kamera Perangkat (Live)", "Unggah dari Galeri File"], horizontal=True)
        
        file_citra = None
        if metode_input == "Kamera Perangkat (Live)":
            file_citra = st.camera_input("Bidik Objek Sayuran")
        else:
            file_citra = st.file_uploader("Pilih file foto dari penyimpanan...", type=["jpg", "jpeg", "png"])
            
        if file_citra is not None:
            image_obj = Image.open(file_citra)
            array_np = np.array(image_obj)
            
            st.image(image_obj, caption="Pratinjau Gambar Masukan", use_container_width=True)
            
            if st.button("Jalankan Pemindaian Analisis 🚀", type="primary"):
                nama_sayur, kondisi_sayur, hari_sisa = cek_kondisi_mobile_desktop(array_np, komoditas_pilihan)
                
                if hari_sisa == -1:
                    st.error(f"Kegagalan Analisis: {kondisi_sayur}")
                else:
                    suhu_ideal = rekomendasi_suhu(nama_sayur)
                    teks_hari = f"{hari_sisa} Hari"
                    
                    st.success("Proses Deteksi Selesai!")
                    kolom_1, kolom_2 = st.columns(2)
                    with kolom_1:
                        st.metric("Komoditas Terdeteksi", nama_sayur)
                        st.metric("Kondisi Fisik", kondisi_sayur)
                    with kolom_2:
                        st.metric("Estimasi Sisa Kesegaran", teks_hari)
                        st.metric("Rekomendasi Batas Suhu", suhu_ideal)
                        
                    # Prosedur penulisan otomatis ke riwayat basis data SQLite3
                    conn = sqlite3.connect(DB_ANALISIS_PATH)
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT INTO riwayat_pindai (komoditas, kondisi, sisa_segar, suhu_simpan) VALUES (?, ?, ?, ?)",
                        (nama_sayur, kondisi_sayur, teks_hari, suhu_ideal)
                    )
                    conn.commit()
                    conn.close()
                    st.toast("Sukses merekam data ke logistik_hortikultura.db!")
                    
    with tab_database:
        st.subheader("Viewer Record DB Browser")
        if st.button("Segarkan Data Tabel 🔄"):
            st.rerun()
            
        # Mengambil baris data riwayat dari database sqlite lokal
        conn = sqlite3.connect(DB_ANALISIS_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, komoditas, kondisi, sisa_segar, suhu_simpan FROM riwayat_pindai ORDER BY id DESC")
        isi_tabel = cursor.fetchall()
        conn.close()
        
        if isi_tabel:
            # Komponen dataframe web yang adaptif terhadap geseran layar sentuh mobile
            st.dataframe(
                isi_tabel, 
                column_config={
                    "0": "ID Data", "1": "Jenis Komoditas", "2": "Kondisi", "3": "Ketahanan", "4": "Batas Suhu"
                },
                use_container_width=True
            )
        else:
            st.info("Belum ada riwayat pindaian terdeteksi di dalam database.")

# ----------------- HALAMAN AUTENTIKASI (LOGIN / SIGN UP) -----------------
else:
    st.title("🔒 Gerbang Akses Sistem")
    pilihan_form = st.radio("Metode Otentikasi", ["Masuk Aplikasi (Log In)", "Pendaftaran Pengguna Baru (Sign Up)"], horizontal=True)
    
    if pilihan_form == "Masuk Aplikasi (Log In)":
        st.subheader("Log In Akun")
        input_user = st.text_input("Username / Email")
        input_pass = st.text_input("Kata Sandi", type="password")
        
        if st.button("MASUK SISTEM", type="primary"):
            conn = sqlite3.connect(DB_LOGIN_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM data_pengguna WHERE email=? AND password=?", (input_user, input_pass))
            akun_ditemukan = cursor.fetchone()
            conn.close()
            
            if akun_ditemukan:
                st.session_state.is_logged_in = True
                st.success("Otentikasi Berhasil! Mengalihkan halaman...")
                st.rerun()
            else:
                st.error("Kombinasi Username atau Kata Sandi salah!")
                
    elif pilihan_form == "Pendaftaran Pengguna Baru (Sign Up)":
        st.subheader("Sign Up Akun Baru")
        daftar_email = st.text_input("Masukkan Alamat Email")
        daftar_pass = st.text_input("Masukkan Kata Sandi Baru", type="password")
        konfirm_pass = st.text_input("Ulangi Kata Sandi", type="password")
        
        if st.button("DAFTARKAN AKUN"):
            if daftar_email == "" or daftar_pass == "":
                st.warning("Seluruh inputan data tidak boleh kosong!")
            elif daftar_pass != konfirm_pass:
                st.error("Konfirmasi sandi tidak sesuai!")
            else:
                conn = sqlite3.connect(DB_LOGIN_PATH)
                cursor = conn.cursor()
                cursor.execute("INSERT INTO data_pengguna (email, password) VALUES (?, ?)", (daftar_email, daftar_pass))
                conn.commit()
                conn.close()
                st.success("Akun baru berhasil terdaftar secara permanen! Silakan beralih ke form 'Log In'.")