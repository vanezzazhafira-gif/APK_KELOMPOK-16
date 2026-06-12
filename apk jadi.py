import flet as ft
import sqlite3
import cv2
import numpy as np
import os

# Konfigurasi Database
DB_LOGIN_PATH = "manajemen_akses.db"
DB_ANALISIS_PATH = "logistik_hortikultura.db"

def inisialisasi_db():
    # DB Login
    conn = sqlite3.connect(DB_LOGIN_PATH)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS data_pengguna 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT, password TEXT)''')
    conn.commit()
    conn.close()

    # DB Analisis
    conn = sqlite3.connect(DB_ANALISIS_PATH)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS riwayat_pindai 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, komoditas TEXT, kondisi TEXT, sisa_segar TEXT, suhu_simpan TEXT)''')
    conn.commit()
    conn.close()

def rekomendasi_suhu(jenis):
    if jenis == "Wortel": return "0 - 4 °C"
    elif jenis == "Cabai": return "7 - 10 °C"
    elif jenis == "Brokoli": return "0 - 2 °C"
    return "-"

def cek_kondisi_citra(img_path, jenis):
    img = cv2.imread(img_path)
    if img is None: return "Error", "Gagal load gambar", -1

    # Menggunakan full gambar jika di mobile (karena selectROI OpenCV tidak jalan di HP)
    hsv = cv2.cvtColor(cv2.GaussianBlur(img, (5, 5), 0), cv2.COLOR_BGR2HSV)
    
    mask_orange = cv2.inRange(hsv, np.array([4, 65, 45]), np.array([22, 255, 255]))
    mask_red = cv2.bitwise_or(
        cv2.inRange(hsv, np.array([0, 100, 100]), np.array([10, 255, 255])),
        cv2.inRange(hsv, np.array([170, 100, 100]), np.array([180, 255, 255]))
    )
    mask_green = cv2.inRange(hsv, np.array([35, 45, 35]), np.array([85, 255, 255]))
    
    total_pix = img.shape[0] * img.shape[1]
    pct_orange = (cv2.countNonZero(mask_orange) / total_pix) * 100
    pct_red = (cv2.countNonZero(mask_red) / total_pix) * 100
    pct_green = (cv2.countNonZero(mask_green) / total_pix) * 100

    if max(pct_orange, pct_red, pct_green) < 2:
        return "Error", "Objek sayuran tidak dikenali.", -1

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

def main(page: ft.Page):
    page.title = "Logistik Hortikultura"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.scroll = "adaptive"
    
    # Inisialisasi database di awal aplikasi
    inisialisasi_db()
    
    selected_image_path = ft.Text(visible=False)
    
    # --- DIALOG NOTIFIKASI ---
    def show_alert(message, title="Informasi"):
        def close_dlg(e):
            page.dialog.open = False
            page.update()
        page.dialog = ft.AlertDialog(
            title=ft.Text(title),
            content=ft.Text(message),
            actions=[ft.TextButton("OK", on_click=close_dlg)],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.dialog.open = True
        page.update()

    # --- ROUTING/NAVIGASI HALAMAN ---
    def ganti_halaman(view_name):
        page.views.clear()
        if view_name == "login":
            page.views.append(view_login())
        elif view_name == "signup":
            page.views.append(view_signup())
        elif view_name == "dashboard":
            page.views.append(view_dashboard())
        page.update()

    # ==============================================================================
    # VIEW: LOGIN
    # ==============================================================================
    def view_login():
        txt_user = ft.TextField(label="Username / Email", width=350, icon=ft.icons.PERSON)
        txt_pass = ft.TextField(label="Password", password=True, can_reveal_password=True, width=350, icon=ft.icons.LOCK)
        
        def proses_login(e):
            if not txt_user.value or not txt_pass.value:
                show_alert("Semua data wajib diisi!", "Gagal")
                return
            conn = sqlite3.connect(DB_LOGIN_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM data_pengguna WHERE email=? AND password=?", (txt_user.value, txt_pass.value))
            user = cursor.fetchone()
            conn.close()
            
            if user:
                ganti_halaman("dashboard")
            else:
                show_alert("Username atau Password salah!", "Gagal")

        return ft.View(
            "/login",
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Card(
                    content=ft.Container(
                        padding=25,
                        content=ft.Column(
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Icon(ft.icons.LOCAL_SHIPPING, size=50, color=ft.colors.GREEN_700),
                                ft.Text("LOG IN", size=24, weight=ft.FontWeight.BOLD, color=ft.colors.GREEN_700),
                                ft.Divider(),
                                txt_user, txt_pass,
                                ft.ElevatedButton("LOG IN", on_click=proses_login, bgcolor=ft.colors.GREEN_700, color=ft.colors.WHITE, width=350),
                                ft.TextButton("Belum punya akun? Buat Akun", on_click=lambda _: ganti_halaman("signup"))
                            ]
                        )
                    )
                )
            ]
        )

    # ==============================================================================
    # VIEW: SIGNUP
    # ==============================================================================
    def view_signup():
        txt_email = ft.TextField(label="Email", width=350)
        txt_pass = ft.TextField(label="Password", password=True, width=350)
        txt_confirm = ft.TextField(label="Konfirmasi Password", password=True, width=350)

        def proses_signup(e):
            if txt_pass.value != txt_confirm.value:
                show_alert("Password tidak cocok!", "Error")
                return
            try:
                conn = sqlite3.connect(DB_LOGIN_PATH)
                cursor = conn.cursor()
                cursor.execute("INSERT INTO data_pengguna (email, password) VALUES (?, ?)", (txt_email.value, txt_pass.value))
                conn.commit()
                conn.close()
                show_alert("Akun berhasil dibuat! Silakan login.", "Sukses")
                ganti_halaman("login")
            except Exception as ex:
                show_alert(f"Gagal mendaftar: {ex}", "Error")

        return ft.View(
            "/signup",
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Card(
                    content=ft.Container(
                        padding=25,
                        content=ft.Column(
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Text("SIGN UP", size=24, weight=ft.FontWeight.BOLD, color=ft.colors.GREEN_700),
                                ft.Divider(),
                                txt_email, txt_pass, txt_confirm,
                                ft.ElevatedButton("DAFTAR", on_click=proses_signup, bgcolor=ft.colors.GREEN_700, color=ft.colors.WHITE, width=350),
                                ft.TextButton("Sudah punya akun? Login", on_click=lambda _: ganti_halaman("login"))
                            ]
                        )
                    )
                )
            ]
        )

    # ==============================================================================
    # VIEW: DASHBOARD
    # ==============================================================================
    def view_dashboard():
        cb_komoditas = ft.Dropdown(
            label="Pilih Komoditas",
            options=[ft.dropdown.Option("Wortel"), ft.dropdown.Option("Cabai"), ft.dropdown.Option("Brokoli")],
            value="Wortel", width=300
        )
        
        lbl_info = ft.Text("Hasil Pindai Sistem\n====================\nKomoditas: -\nKondisi: -\nSisa: -\nSuhu Simpan: -", size=14, font_family="monospace")
        img_preview = ft.Image(src="https://placehold.co/460x240?text=Preview+Gambar", width=460, height=240, fit=ft.ImageFit.CONTAIN)
        
        dt_riwayat = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("ID")),
                ft.DataColumn(ft.Text("Komoditas")),
                ft.DataColumn(ft.Text("Kondisi")),
                ft.DataColumn(ft.Text("Sisa")),
                ft.DataColumn(ft.Text("Suhu")),
            ],
            rows=[]
        )

        def refresh_table():
            dt_riwayat.rows.clear()
            try:
                conn = sqlite3.connect(DB_ANALISIS_PATH)
                cursor = conn.cursor()
                cursor.execute("SELECT id, komoditas, kondisi, sisa_segar, suhu_simpan FROM riwayat_pindai ORDER BY id DESC")
                for row in cursor.fetchall():
                    dt_riwayat.rows.append(ft.DataRow(cells=[ft.DataCell(ft.Text(str(cell))) for cell in row]))
                conn.close()
            except:
                pass
            page.update()

        # Handler File Picker (Pilih Foto)
        def on_file_result(e: ft.FilePickerResultEvent):
            if e.files:
                selected_image_path.value = e.files[0].path
                img_preview.src = e.files[0].path
                page.update()

        file_picker = ft.FilePicker(on_result=on_file_result)
        page.overlay.append(file_picker)

        def jalankan_analisis(e):
            if not selected_image_path.value:
                show_alert("Silakan pilih foto terlebih dahulu!", "Peringatan")
                return
            
            nama, kondisi, sisa = cek_kondisi_citra(selected_image_path.value, cb_komoditas.value)
            if sisa == -1:
                show_alert(kondisi, "Error Analisis")
                return
                
            suhu = rekomendasi_suhu(nama)
            sisa_hari = f"{sisa} Hari"
            
            lbl_info.value = f"Hasil Pindai Sistem\n====================\nKomoditas   : {nama}\nKondisi     : {kondisi}\nSisa Segar  : {sisa_hari}\nSuhu Simpan : {suhu}"
            
            # Simpan ke DB
            conn = sqlite3.connect(DB_ANALISIS_PATH)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO riwayat_pindai (komoditas, kondisi, sisa_segar, suhu_simpan) VALUES (?, ?, ?, ?)", (nama, kondisi, sisa_hari, suhu))
            conn.commit()
            conn.close()
            
            refresh_table()

        refresh_table()

        # Layout Dashboard Responsive (Bisa menyesuaikan layar HP dan Desktop)
        return ft.View(
            "/dashboard",
            controls=[
                ft.AppBar(title=ft.Text("DASHBOARD LOGISTIK HORTIKULTURA"), bgcolor=ft.colors.GREEN_700, color=ft.colors.WHITE, center_title=True),
                ft.ResponsiveRow([
                    # Kolom Kiri: Input & Kamera
                    ft.Column([
                        ft.Card(content=ft.Container(padding=15, content=ft.Column([
                            cb_komoditas,
                            img_preview,
                            ft.Row([
                                ft.ElevatedButton("Pilih Foto Galeri", icon=ft.icons.PHOTO, on_click=lambda _: file_picker.pick_files(allow_multiple=False, file_type=ft.FilePickerFileType.IMAGE)),
                                ft.ElevatedButton("Analisis Gambar", icon=ft.icons.ANALYTICS, on_click=jalankan_analisis, bgcolor=ft.colors.GREEN, color=ft.colors.WHITE),
                            ], alignment=ft.MainAxisAlignment.CENTER)
                        ])))
                    ], col={"sm": 12, "md": 6}),
                    
                    # Kolom Kanan: Hasil & Tabel Riwayat
                    ft.Column([
                        ft.Card(content=ft.Container(padding=15, content=ft.Column([
                            ft.Text("Output Scan", weight=ft.FontWeight.BOLD, size=16),
                            lbl_info,
                        ]))),
                        ft.Card(content=ft.Container(padding=15, content=ft.Column([
                            ft.Text("Riwayat Database", weight=ft.FontWeight.BOLD, size=16),
                            ft.Container(content=dt_riwayat, on_scroll=lambda _: None, height=200, scroll=ft.ScrollMode.ADAPTIVE)
                        ])))
                    ], col={"sm": 12, "md": 6}),
                ])
            ]
        )

    # Jalankan Halaman Pertama
    ganti_halaman("login")

# Jalankan Aplikasi
if __name__ == "__main__":
    ft.run(target=main)