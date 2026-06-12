import sys
import sqlite3
import cv2
import numpy as np
import base64
import flet as ft

import os

# Memastikan database tersimpan di folder aman milik Render jika sedang online
if os.path.exists("/data"):
    DB_LOGIN_PATH = "/data/manajemen_akses.db"
    DB_ANALISIS_PATH = "/data/logistik_hortikultura.db"
else:
    DB_LOGIN_PATH = "manajemen_akses.db"
    DB_ANALISIS_PATH = "logistik_hortikultura.db"

def rekomendasi_suhu(jenis):
    if jenis == "Wortel": return "0 - 4 °C"
    elif jenis == "Cabai": return "7 - 10 °C"
    elif jenis == "Brokoli": return "0 - 2 °C"
    return "-"

def cek_kondisi_proses(img_bytes, jenis):
    nparr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None: return "Error", "Gagal load gambar", -1

    hsv = cv2.cvtColor(cv2.GaussianBlur(img, (5, 5), 0), cv2.COLOR_BGR2HSV)
    
    mask_orange = cv2.inRange(hsv, np.array([4, 65, 45]), np.array([22, 255, 255]))
    mask_red = cv2.bitwise_or(
        cv2.inRange(hsv, np.array([0, 100, 100]), np.array([10, 255, 255])),
        cv2.inRange(hsv, np.array([170, 100, 100]), np.array([180, 255, 255]))
    )
    mask_green = cv2.inRange(hsv, np.array([35, 45, 35]), np.array([85, 255, 255]))
    
    total_pixels = img.shape[0] * img.shape[1]
    pct_orange = (cv2.countNonZero(mask_orange) / total_pixels) * 100
    pct_red = (cv2.countNonZero(mask_red) / total_pixels) * 100
    pct_green = (cv2.countNonZero(mask_green) / total_pixels) * 100

    if max(pct_orange, pct_red, pct_green) < 5:
        return "Error", "Objek bukan sayuran yang dikenali.", -1

    d = {"Wortel": pct_orange, "Cabai": pct_red, "Brokoli": pct_green}
    warna_dominan = max(d, key=d.get)

    if jenis != warna_dominan:
        return "Error", f"Salah komoditas! Terdeteksi {warna_dominan}, bukan {jenis}.", -1

    mask_clean = mask_orange if jenis == "Wortel" else (mask_red if jenis == "Cabai" else mask_green)
    if cv2.countNonZero(mask_clean) < 500:
        return "Error", "Objek sayuran tidak terdeteksi jelas.", -1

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
    page.title = "Optimalisasi Logistik Pertanian"
    page.scroll = ft.ScrollMode.ADAPTIVE
    
    # Menjaga state gambar bytes yang diupload
    uploaded_file_bytes = None

    def show_message(title, text):
        def close_dialog(e):
            dialog.open = False
            page.update()
        dialog = ft.AlertDialog(
            title=ft.Text(title),
            content=ft.Text(text),
            actions=[ft.TextButton("OK", on_click=close_dialog)],
        )
        page.overlay.append(dialog)
        dialog.open = True
        page.update()

    # Navigasi Halaman
    def go_to_signup(e):
        page.clean()
        page.add(view_signup())
        page.update()

    def go_to_login(e):
        page.clean()
        page.add(view_login())
        page.update()

    def go_to_dashboard():
        page.clean()
        page.add(view_dashboard())
        page.update()

    # --- 1. HALAMAN LOGIN (SESUAI UKURAN & DESAIN ASLI PYQT5) ---
    def view_login():
        username_input = ft.TextField(width=421, height=71, hint_text="Username", border_radius=0, bgcolor=ft.colors.WHITE)
        password_input = ft.TextField(width=421, height=71, hint_text="Password", password=True, border_radius=0, bgcolor=ft.colors.WHITE)
        
        def login_click(e):
            u = username_input.value
            p = password_input.value
            try:
                conn = sqlite3.connect(DB_LOGIN_PATH)
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM data_pengguna WHERE email=? AND password=?", (u, p))
                user = cursor.fetchone()
                conn.close()

                if user:
                    show_message("Berhasil", "Login Berhasil")
                    go_to_dashboard()
                else:
                    show_message("Gagal", "Username atau Password Salah")
            except sqlite3.OperationalError:
                show_message("Error Database", f"File '{DB_LOGIN_PATH}' bermasalah.\nPastikan nama tabel 'data_pengguna' benar.")

        return ft.Container(
            width=536,
            height=851,
            image_src="login.jpeg",
            image_fit=ft.ImageFit.FILL,
            content=ft.Stack([
                ft.Container(content=username_input, left=50, top=280),
                ft.Container(content=password_input, left=50, top=400),
                ft.Container(content=ft.ElevatedButton("LOG IN", on_click=login_click, width=181, height=51, bgcolor=ft.colors.GREY_300, color=ft.colors.BLACK), left=170, top=510),
                ft.Container(content=ft.TextButton("Create Account", on_click=go_to_signup, width=120, height=25), left=290, top=635)
            ])
        )

    # --- 2. HALAMAN SIGN UP (SESUAI UKURAN & DESAIN ASLI PYQT5) ---
    def view_signup():
        email_input = ft.TextField(width=261, height=41, hint_text="Email", border_radius=0, bgcolor=ft.colors.WHITE)
        password_input = ft.TextField(width=261, height=41, hint_text="Password", password=True, border_radius=0, bgcolor=ft.colors.WHITE)
        confirm_input = ft.TextField(width=261, height=41, hint_text="Confirm Password", password=True, border_radius=0, bgcolor=ft.colors.WHITE)
        
        def signup_click(e):
            em = email_input.value
            p = password_input.value
            c = confirm_input.value

            if em == "" or p == "":
                show_message("Error", "Semua data harus diisi")
                return
            if p != c:
                show_message("Error", "Password tidak sama")
                return

            try:
                conn = sqlite3.connect(DB_LOGIN_PATH)
                cursor = conn.cursor()
                cursor.execute("INSERT INTO data_pengguna (email, password) VALUES (?, ?)", (em, p))
                conn.commit()
                conn.close()
                show_message("Berhasil", "Akun berhasil dibuat dan tersimpan di DB Browser!")
                go_to_login(None)
            except sqlite3.OperationalError:
                show_message("Error Database", f"Gagal menulis ke database '{DB_LOGIN_PATH}'.")

        return ft.Container(
            width=535,
            height=849,
            image_src="signup.jpg",
            image_fit=ft.ImageFit.FILL,
            content=ft.Stack([
                ft.Container(content=email_input, left=140, top=250),
                ft.Container(content=password_input, left=140, top=320),
                ft.Container(content=confirm_input, left=140, top=390),
                ft.Container(content=ft.ElevatedButton("Sign Up", on_click=signup_click, width=121, height=41, bgcolor=ft.colors.GREY_300, color=ft.colors.BLACK), left=200, top=480),
                ft.Container(content=ft.TextButton("Log In", on_click=go_to_login, width=81, height=20), left=330, top=580)
            ])
        )

    # --- 3. DASHBOARD LOGISTIK (PERTANIAN TKINTER LAYOUT) ---
    def view_dashboard():
        nonlocal uploaded_file_bytes
        
        cb_komoditas = ft.Dropdown(
            options=[ft.dropdown.Option("Wortel"), ft.dropdown.Option("Cabai"), ft.dropdown.Option("Brokoli")],
            value="Wortel",
            width=400
        )
        
        img_preview = ft.Image(width=460, height=240, fit=ft.ImageFit.CONTAIN)
        lbl_preview_alt = ft.Container(content=ft.Text("[ Preview ]", text_align=ft.TextAlign.CENTER), bgcolor=ft.colors.GREY_300, width=460, height=240, alignment=ft.alignment.center)
        
        lbl_info_scan = ft.Text(
            "Hasil Pindai Sistem\n====================\nKomoditas : -\nKondisi   : -\nSisa      : -\nSuhu Simpan : -",
            font_family="Consolas", size=12
        )
        
        table_history = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("ID")),
                ft.DataColumn(ft.Text("Nama")),
                ft.DataColumn(ft.Text("Kondisi")),
                ft.DataColumn(ft.Text("Sisa")),
                ft.DataColumn(ft.Text("Suhu")),
            ],
            rows=[]
        )

        def load_data_from_db():
            table_history.rows.clear()
            try:
                conn = sqlite3.connect(DB_ANALISIS_PATH)
                cursor = conn.cursor()
                cursor.execute("SELECT id, komoditas, kondisi, sisa_segar, suhu_simpan FROM riwayat_pindai")
                rows = cursor.fetchall()
                conn.close()
                for row in rows:
                    table_history.rows.append(
                        ft.DataRow(cells=[ft.DataCell(ft.Text(str(r))) for r in row])
                    )
            except sqlite3.OperationalError:
                pass
            page.update()

        def on_file_result(e: ft.FilePickerResultEvent):
            nonlocal uploaded_file_bytes
            if e.files:
                file = e.files[0]
                with open(file.path, "rb") as f:
                    uploaded_file_bytes = f.read()
                encoded = base64.b64encode(uploaded_file_bytes).decode("utf-8")
                img_preview.src_base64 = encoded
                lbl_preview_alt.visible = False
                img_preview.visible = True
                page.update()

        file_picker = ft.FilePicker(on_result=on_file_result)
        page.overlay.append(file_picker)

        def run_analysis(e):
            nonlocal uploaded_file_bytes
            if uploaded_file_bytes is None:
                show_message("Peringatan", "Pilih foto dulu!")
                return
            
            nama, kondisi, sisa = cek_kondisi_proses(uploaded_file_bytes, cb_komoditas.value)
            if sisa == -1:
                show_message("Error", kondisi)
                return
                
            suhu = rekomendasi_suhu(nama)
            sisa_hari = f"{sisa} Hari"

            text = f"Hasil Pindai Sistem\n====================\nKomoditas   : {nama}\nKondisi     : {kondisi}\nSisa Segar  : {sisa_hari}\nSuhu Simpan : {suhu}"
            lbl_info_scan.value = text
            
            try:
                conn = sqlite3.connect(DB_ANALISIS_PATH)
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO riwayat_pindai (komoditas, kondisi, sisa_segar, suhu_simpan) VALUES (?, ?, ?, ?)",
                    (nama, kondisi, sisa_hari, suhu)
                )
                conn.commit()
                conn.close()
                load_data_from_db()
            except sqlite3.OperationalError as ex:
                show_message("Database Error", f"Gagal menyimpan data ke DB Browser:\n{ex}")

        load_data_from_db()

        # Penyusunan Layout Panel Kiri dan Kanan Persis Sesuai Tkinter Asli
        panel_input_kiri = ft.Container(
            content=ft.Column([
                ft.Text(" Panel Input Scanner ", weight=ft.FontWeight.BOLD),
                cb_komoditas,
                lbl_preview_alt,
                img_preview,
                ft.ElevatedButton("Pilih Foto dari Galeri / Kamera HP", on_click=lambda _: file_picker.pick_files(allow_multiple=False), bgcolor=ft.colors.ORANGE_700, color=ft.colors.WHITE, width=400),
                ft.ElevatedButton("Jalankan Analisis", on_click=run_analysis, bgcolor=ft.colors.GREEN_800, color=ft.colors.WHITE, width=400, height=45),
            ]),
            border=ft.border.all(1, ft.colors.GREY_400), padding=15, bgcolor=ft.colors.WHITE, expand=True
        )

        panel_dashboard_kanan = ft.Container(
            content=ft.Column([
                ft.Text(" Dashboard ", weight=ft.FontWeight.BOLD),
                ft.Container(content=lbl_info_scan, bgcolor=ft.colors.GREY_100, padding=10, width=500),
                ft.Container(content=table_history, overflow_x=ft.ScrollMode.ALWAYS, overflow_y=ft.ScrollMode.ALWAYS, height=350)
            ]),
            border=ft.border.all(1, ft.colors.GREY_400), padding=15, bgcolor=ft.colors.WHITE, expand=True
        )

        return ft.Column([
            ft.Container(
                content=ft.Text("OPTIMALISASI DISTRIBUSI LOGISTIK HORTIKULTURA", weight=ft.FontWeight.BOLD, color=ft.colors.WHITE),
                bgcolor=ft.colors.GREEN_900, padding=15, alignment=ft.alignment.center, width=1120
            ),
            ft.Row([
                panel_input_kiri,
                panel_dashboard_kanan
            ], alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.START)
        ], width=1120)

    # Membuka aplikasi pertama kali di halaman Login
    page.add(view_login())

# Menyalakan mesin server web lokal Flet
if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.WEB_BROWSER)