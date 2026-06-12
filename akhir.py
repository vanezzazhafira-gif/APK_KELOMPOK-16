import sys
import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
from PyQt5 import QtWidgets, QtCore, QtGui
import sqlite3

# Variabel global untuk menandai apakah login sukses atau tidak
LOGIN_SUCCESS = False

# ==============================================================================
# 1. BAGIAN PYQT5: LOGIN & SIGN UP
# ==============================================================================

class LoginWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Login")
        self.resize(536, 851)

        self.centralwidget = QtWidgets.QWidget()
        self.setCentralWidget(self.centralwidget)

        self.label = QtWidgets.QLabel(self.centralwidget)
        self.label.setGeometry(0, 0, 531, 811)
        self.label.setPixmap(QtGui.QPixmap("login.jpeg"))
        self.label.setScaledContents(True)

        self.username = QtWidgets.QLineEdit(self.centralwidget)
        self.username.setGeometry(50, 280, 421, 71)
        self.username.setPlaceholderText("Username")

        self.password = QtWidgets.QLineEdit(self.centralwidget)
        self.password.setGeometry(50, 400, 421, 71)
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QtWidgets.QLineEdit.Password)

        self.btn_login = QtWidgets.QPushButton("LOG IN", self.centralwidget)
        self.btn_login.setGeometry(170, 510, 181, 51)

        self.btn_signup = QtWidgets.QPushButton("Create Account", self.centralwidget)
        self.btn_signup.setGeometry(300, 638, 100, 25)

        self.btn_login.clicked.connect(self.login)
        self.btn_signup.clicked.connect(self.open_signup)

    def open_signup(self):
        self.signup_window = SignupWindow()
        self.signup_window.show()
        self.close()

    def login(self):
        global LOGIN_SUCCESS
        username = self.username.text()
        password = self.password.text()

        try:
            conn = sqlite3.connect("hasil_login.db")
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM data_pengguna WHERE email = ? AND password = ?", (username, password))
            user = cursor.fetchone()
            conn.close()

            if user:
                QtWidgets.QMessageBox.information(
                    self,
                    "Berhasil",
                    "Login Berhasil"
                )
                LOGIN_SUCCESS = True  
                self.close()          
                return

            QtWidgets.QMessageBox.warning(
                self,
                "Gagal",
                "Username atau Password Salah"
            )

        except FileNotFoundError:
            QtWidgets.QMessageBox.warning(
                self,
                "Error",
                "Belum ada akun yang terdaftar"
            )


class SignupWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Sign Up")
        self.resize(535, 849)

        self.centralwidget = QtWidgets.QWidget()
        self.setCentralWidget(self.centralwidget)

        self.label = QtWidgets.QLabel(self.centralwidget)
        self.label.setGeometry(0, 0, 531, 791)
        self.label.setPixmap(QtGui.QPixmap("signup.jpg"))
        self.label.setScaledContents(True)

        self.email = QtWidgets.QLineEdit(self.centralwidget)
        self.email.setGeometry(140, 250, 261, 41)
        self.email.setPlaceholderText("Email")

        self.password = QtWidgets.QLineEdit(self.centralwidget)
        self.password.setGeometry(140, 320, 261, 41)
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QtWidgets.QLineEdit.Password)

        self.confirm = QtWidgets.QLineEdit(self.centralwidget)
        self.confirm.setGeometry(140, 390, 261, 41)
        self.confirm.setPlaceholderText("Confirm Password")
        self.confirm.setEchoMode(QtWidgets.QLineEdit.Password)

        self.btn_signup = QtWidgets.QPushButton("Sign Up", self.centralwidget)
        self.btn_signup.setGeometry(200, 480, 121, 41)

        self.btn_login = QtWidgets.QPushButton("Log In", self.centralwidget)
        self.btn_login.setGeometry(330, 580, 81, 20)

        self.btn_signup.clicked.connect(self.signup)
        self.btn_login.clicked.connect(self.open_login)

    def signup(self):
        email = self.email.text()
        password = self.password.text()
        confirm = self.confirm.text()

        if email == "" or password == "":
            QtWidgets.QMessageBox.warning(
                self,
                "Error",
                "Semua data harus diisi"
            )
            return

        if password != confirm:
            QtWidgets.QMessageBox.warning(
                self,
                "Error",
                "Password tidak sama"
            )
            return

        conn = sqlite3.connect("hasil_login.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO data_pengguna (email, password) VALUES (?, ?)", (email, password))
        conn.commit()
        conn.close()

        QtWidgets.QMessageBox.information(
            self,
            "Berhasil",
            "Akun berhasil dibuat"
        )

        self.open_login()

    def open_login(self):
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()


# ==============================================================================
# 2. BAGIAN TKINTER: DASHBOARD LOGISTIK (SUDAH DIOPTIMASI)
# ==============================================================================

def rekomendasi_suhu(jenis):
    if jenis == "Wortel":
        return "0 - 4 °C"
    elif jenis == "Cabai":
        return "7 - 10 °C"
    elif jenis == "Brokoli":
        return "0 - 2 °C"
    else:
        return "-"

def cek_kondisi_roi(img_path, jenis, roi):
    img = cv2.imread(img_path)
    if img is None: return "Error", "Gagal load gambar", 0

    x, y, w, h = roi
    img_roi = img[y:y+h, x:x+w]
    
    hsv = cv2.cvtColor(cv2.GaussianBlur(img_roi, (5, 5), 0), cv2.COLOR_BGR2HSV)
    
    mask_orange = cv2.inRange(hsv, np.array([4, 65, 45]), np.array([22, 255, 255]))
    
    lower_red1 = np.array([0, 100, 100])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 100, 100])
    upper_red2 = np.array([180, 255, 255])
    mask_red1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask_red2 = cv2.inRange(hsv, lower_red2, upper_red2)
    mask_red = cv2.bitwise_or(mask_red1, mask_red2)
    
    mask_green = cv2.inRange(hsv, np.array([35, 45, 35]), np.array([85, 255, 255]))
    
    count_orange = cv2.countNonZero(mask_orange)
    count_red = cv2.countNonZero(mask_red)
    count_green = cv2.countNonZero(mask_green)
    
    total_roi = img_roi.shape[0] * img_roi.shape[1]
    pct_orange = (count_orange / total_roi) * 100
    pct_red = (count_red / total_roi) * 100
    pct_green = (count_green / total_roi) * 100

    if max(pct_orange, pct_red, pct_green) < 5:
        return "Error", "Objek bukan sayuran yang dikenali.", -1

    d = {"Wortel": pct_orange, "Cabai": pct_red, "Brokoli": pct_green}
    warna_dominan = max(d, key=d.get)

    if jenis != warna_dominan:
        return "Error", f"Salah komoditas! Sistem mendeteksi {warna_dominan}, bukan {jenis}.", -1

    if jenis == "Wortel": mask_clean = mask_orange
    elif jenis == "Cabai": mask_clean = mask_red
    else: mask_clean = mask_green

    luas_objek = cv2.countNonZero(mask_clean)
    if luas_objek < 500:
        return "Error", "Objek sayuran tidak terdeteksi dengan jelas.", -1

    mask_black = cv2.inRange(hsv, np.array([0,0,0]), np.array([180,255,70]))
    mask_yellow = cv2.inRange(hsv, np.array([18,40,40]), np.array([40,255,255]))

    damage_pct = (cv2.countNonZero(cv2.bitwise_and(mask_black, mask_clean)) / luas_objek) * 100
    yellow_pct = (cv2.countNonZero(cv2.bitwise_and(mask_yellow, mask_clean)) / luas_objek) * 100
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


class AppLogistik:
    def __init__(self, root):
        self.root = root
        self.root.title("Optimalisasi Logistik Pertanian")
        self.root.geometry("1120x660")
        self.current_img_path = None
        self.roi = None
        self.data_stok = []
        
        # PERBAIKAN: Set None dulu agar window Tkinter bisa terbuka instan tanpa delay hardware
        self.cap = None 
        self.is_camera_on = False
        self.current_frame = None
        
        self.init_ui()
        self.update_live_camera()
        
    def init_ui(self):
        lbl_header = tk.Label(self.root, text="OPTIMALISASI DISTRIBUSI LOGISTIK HORTIKULTURA", font=("Helvetica", 12, "bold"), bg="#1b5e20", fg="white", pady=12)
        lbl_header.pack(fill=tk.X)
        
        container = tk.Frame(self.root, bg="#f4f7f5")
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        frame_kiri = tk.LabelFrame(container, text=" Panel Input Scanner ", font=("Helvetica", 10, "bold"), bg="white", padx=12, pady=12)
        frame_kiri.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.cb_komoditas = ttk.Combobox(frame_kiri, values=["Wortel", "Cabai", "Brokoli"], state="readonly")
        self.cb_komoditas.set("Wortel")
        self.cb_komoditas.pack(fill=tk.X, pady=5)
        
        self.lbl_preview = tk.Label(frame_kiri, text="[ Preview ]", bg="#e0e0e0", height=15)
        self.lbl_preview.pack(fill=tk.BOTH, expand=True)
        
        self.btn_cam = tk.Button(frame_kiri, text="Buka Kamera", command=self.toggle_camera, bg="#1976d2", fg="white")
        self.btn_cam.pack(fill=tk.X, pady=2)
        tk.Button(frame_kiri, text="Pilih Foto dari Galeri", command=self.browse_file, bg="#ff9800", fg="white").pack(fill=tk.X, pady=2)
        tk.Button(frame_kiri, text="Tandai Area Sayur (ROI)", command=self.select_roi, bg="#7b1fa2", fg="white").pack(fill=tk.X, pady=2)
        tk.Button(frame_kiri, text="Jalankan Analisis", command=self.process_image, bg="#2e7d32", fg="white", font=("Helvetica", 10, "bold")).pack(fill=tk.X, pady=8)

        frame_kanan = tk.LabelFrame(container, text=" Dashboard ", font=("Helvetica", 10, "bold"), bg="white")
        frame_kanan.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.lbl_info_scan = tk.Label(
            frame_kanan,
            text="Hasil Pindai Sistem\n"
                 "====================\n"
                 "Komoditas : -\n"
                 "Kondisi   : -\n"
                 "Sisa      : -\n"
                 "Suhu Simpan : -",
            justify=tk.LEFT,
            bg="#f9f9f9",
            font=("Consolas", 10)
        )
        self.lbl_info_scan.pack(fill=tk.X, pady=10)
        
        self.tree = ttk.Treeview(frame_kanan, columns=("ID", "Nama", "Kondisi", "Sisa", "Suhu"), show="headings")
        for col in ["ID", "Nama", "Kondisi", "Sisa", "Suhu"]: 
            self.tree.heading(col, text=col)
        
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Nama", width=150)
        self.tree.column("Kondisi", width=180)
        self.tree.column("Sisa", width=100, anchor="center")
        self.tree.column("Suhu", width=120, anchor="center")
        
        self.tree.pack(fill=tk.BOTH, expand=True)

    def load_data_db(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = sqlite3.connect("hasil_analisis.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM riwayat_pindai")
        rows = cursor.fetchall()
        conn.close()
        for data in rows:
            self.tree.insert("", tk.END, values=data)

    def select_roi(self):
        if not self.current_img_path:
            messagebox.showwarning("Peringatan", "Pilih foto dulu!")
            return
        img = cv2.imread(self.current_img_path)
        r = cv2.selectROI("Tandai Area Sayur (ENTER utk Simpan)", img, fromCenter=False, showCrosshair=True)
        cv2.destroyWindow("Tandai Area Sayur (ENTER utk Simpan)")
        if r[2] > 0 and r[3] > 0:
            self.roi = r
            messagebox.showinfo("Info", "Area berhasil ditandai!")

    def browse_file(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp")])
        if path:
            self.current_img_path = path
            self.roi = None
            self.render_preview(path)

    def process_image(self):
        if not self.current_img_path: return
        if not self.roi:
            img = cv2.imread(self.current_img_path)
            self.roi = (0, 0, img.shape[1], img.shape[0])
            
        nama, kondisi, sisa = cek_kondisi_roi(self.current_img_path, self.cb_komoditas.get(), self.roi)
        
        if sisa == -1:
            messagebox.showerror("Error", kondisi)
            return
            
        suhu = rekomendasi_suhu(nama)

        text = (
            f"Hasil Pindai Sistem\n"
            f"====================\n"
            f"Komoditas   : {nama}\n"
            f"Kondisi     : {kondisi}\n"
            f"Sisa Segar  : {sisa} Hari\n"
            f"Suhu Simpan : {suhu}"
        )
        self.lbl_info_scan.configure(text=text)
        
        last_id = len(self.tree.get_children()) + 1

        for row in self.tree.get_children():
            self.tree.delete(row)

        self.tree.insert(
            "",
            tk.END,
            values=(
                last_id,
                nama,
                kondisi,
                f"{sisa} Hari",
                suhu
            )
        )

        conn = sqlite3.connect("hasil_analisis.db")
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO riwayat_pindai (komoditas, kondisi, sisa_segar, suhu_simpan) 
            VALUES (?, ?, ?, ?)
        """, (nama, kondisi, sisa, suhu))
        conn.commit()
        conn.close()

        self.load_data_db()

    def toggle_camera(self):
        self.is_camera_on = not self.is_camera_on
        self.btn_cam.configure(text="Capture" if self.is_camera_on else "Buka Kamera")
        
        # PERBAIKAN: Kamera baru diaktifkan di sini saat tombol benar-benar diklik
        if self.is_camera_on:
            if self.cap is None:
                self.cap = cv2.VideoCapture(0)
        else:
            if self.current_frame is not None:
                self.current_img_path = "temp_capture.jpg"
                cv2.imwrite(self.current_img_path, self.current_frame)
                self.render_preview(self.current_img_path)

    def update_live_camera(self):
        # PERBAIKAN: Cek juga apakah objek cap sudah dibuat atau belum
        if self.is_camera_on and self.cap is not None:
            ret, frame = self.cap.read()
            if ret:
                self.current_frame = frame
                img_tk = ImageTk.PhotoImage(Image.fromarray(cv2.cvtColor(cv2.flip(frame, 1), cv2.COLOR_BGR2RGB)).resize((460, 240)))
                self.lbl_preview.configure(image=img_tk, text="")
                self.lbl_preview.image = img_tk
        self.root.after(15, self.update_live_camera)

    def refresh_table(self):
        pass

    def render_preview(self, path):
        try:
            img = Image.open(path)
            img = img.resize((460, 240))
            img_tk = ImageTk.PhotoImage(img)
            self.lbl_preview.configure(image=img_tk, text="")
            self.lbl_preview.image = img_tk
        except Exception as e:
            messagebox.showerror("Error", f"Gagal membuka gambar:\n{e}")

    def on_closing(self):
        if self.cap is not None:
            self.cap.release()
        self.root.destroy()


# ==============================================================================
# 3. ALUR UTAMA (MAIN CONTROLLER EXECUTION)
# ==============================================================================

if __name__ == "__main__":
    qt_app = QtWidgets.QApplication(sys.argv)
    login_window = LoginWindow()
    login_window.show()
    qt_app.exec_()  

    if LOGIN_SUCCESS:
        root = tk.Tk()
        app_dashboard = AppLogistik(root)
        root.protocol("WM_DELETE_WINDOW", app_dashboard.on_closing)
        root.mainloop()