import sys
import cv2
import numpy as np
from PyQt5 import QtWidgets, QtCore, QtGui

# ==============================================================================
# LOGIKA BACKEND (Sama persis dengan logika Anda sebelumnya)
# ==============================================================================
def rekomendasi_suhu(jenis):
    if jenis == "Wortel": return "0 - 4 °C"
    elif jenis == "Cabai": return "7 - 10 °C"
    elif jenis == "Brokoli": return "0 - 2 °C"
    else: return "-"

def cek_kondisi_roi(img_path, jenis, roi):
    img = cv2.imread(img_path)
    if img is None: return "Error", "Gagal load gambar", -1

    x, y, w, h = roi
    img_roi = img[y:y+h, x:x+w]
    hsv = cv2.cvtColor(cv2.GaussianBlur(img_roi, (5, 5), 0), cv2.COLOR_BGR2HSV)
    
    mask_orange = cv2.inRange(hsv, np.array([4, 65, 45]), np.array([22, 255, 255]))
    lower_red1, upper_red1 = np.array([0, 100, 100]), np.array([10, 255, 255])
    lower_red2, upper_red2 = np.array([170, 100, 100]), np.array([180, 255, 255])
    mask_red = cv2.bitwise_or(cv2.inRange(hsv, lower_red1, upper_red1), cv2.inRange(hsv, lower_red2, upper_red2))
    mask_green = cv2.inRange(hsv, np.array([35, 45, 35]), np.array([85, 255, 255]))
    
    pct_orange = (cv2.countNonZero(mask_orange) / (img_roi.shape[0] * img_roi.shape[1])) * 100
    pct_red = (cv2.countNonZero(mask_red) / (img_roi.shape[0] * img_roi.shape[1])) * 100
    pct_green = (cv2.countNonZero(mask_green) / (img_roi.shape[0] * img_roi.shape[1])) * 100

    if max(pct_orange, pct_red, pct_green) < 5:
        return "Error", "Objek bukan sayuran yang dikenali.", -1

    d = {"Wortel": pct_orange, "Cabai": pct_red, "Brokoli": pct_green}
    warna_dominan = max(d, key=d.get)

    if jenis != warna_dominan:
        return "Error", f"Salah komoditas! Terdeteksi {warna_dominan}, bukan {jenis}.", -1

    mask_clean = mask_orange if jenis == "Wortel" else (mask_red if jenis == "Cabai" else mask_green)
    luas_objek = cv2.countNonZero(mask_clean)
    if luas_objek < 500: return "Error", "Objek sayuran tidak terdeteksi jelas.", -1

    damage_pct = (cv2.countNonZero(cv2.bitwise_and(cv2.inRange(hsv, np.array([0,0,0]), np.array([180,255,70])), mask_clean)) / luas_objek) * 100
    yellow_pct = (cv2.countNonZero(cv2.bitwise_and(cv2.inRange(hsv, np.array([18,40,40]), np.array([40,255,255])), mask_clean)) / luas_objek) * 100
    mean_sat = np.mean(hsv[:,:,1])

    score = 0
    if damage_pct > 10: score += 4
    elif damage_pct > 3: score += 2
    if jenis in ["Brokoli", "Cabai"] and yellow_pct > 15: score += 2
    if mean_sat < 60: score += 2
    elif mean_sat < 90: score += 1

    if score >= 4: return jenis, "BUSUK / RUSAK", 0
    elif score >= 2: return jenis, "Kurang Segar", 2
    else: return jenis, "Segar & Alami", 4


# ==============================================================================
# TAMPILAN 1: HALAMAN LOGIN (PyQt5)
# ==============================================================================
class LoginWidget(QtWidgets.QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.resize(536, 851)

        self.label = QtWidgets.QLabel(self)
        self.label.setGeometry(0, 0, 531, 811)
        self.label.setPixmap(QtGui.QPixmap("login.jpeg"))
        self.label.setScaledContents(True)

        self.username = QtWidgets.QLineEdit(self)
        self.username.setGeometry(50, 280, 421, 71)
        self.username.setPlaceholderText("Username")

        self.password = QtWidgets.QLineEdit(self)
        self.password.setGeometry(50, 400, 421, 71)
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QtWidgets.QLineEdit.Password)

        self.btn_login = QtWidgets.QPushButton("LOG IN", self)
        self.btn_login.setGeometry(170, 510, 181, 51)

        self.btn_signup = QtWidgets.QPushButton("Create Account", self)
        self.btn_signup.setGeometry(300, 638, 100, 25)

        self.btn_login.clicked.connect(self.login)
        self.btn_signup.clicked.connect(lambda: self.parent.setCurrentIndex(1))

    def login(self):
        username = self.username.text()
        password = self.password.text()
        try:
            with open("akun.txt", "r") as file:
                akun = file.readlines()
            for data in akun:
                email, pw = data.strip().split(",")
                if username == email and password == pw:
                    QtWidgets.QMessageBox.information(self, "Berhasil", "Login Berhasil")
                    self.parent.setCurrentIndex(2) # Langsung pindah ke Dashboard (Instan!)
                    return
            QtWidgets.QMessageBox.warning(self, "Gagal", "Username atau Password Salah")
        except FileNotFoundError:
            QtWidgets.QMessageBox.warning(self, "Error", "Belum ada akun yang terdaftar")


# ==============================================================================
# TAMPILAN 2: HALAMAN SIGN UP (PyQt5)
# ==============================================================================
class SignupWidget(QtWidgets.QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.resize(535, 849)

        self.label = QtWidgets.QLabel(self)
        self.label.setGeometry(0, 0, 531, 791)
        self.label.setPixmap(QtGui.QPixmap("signup.jpg"))
        self.label.setScaledContents(True)

        self.email = QtWidgets.QLineEdit(self)
        self.email.setGeometry(140, 250, 261, 41)
        self.email.setPlaceholderText("Email")

        self.password = QtWidgets.QLineEdit(self)
        self.password.setGeometry(140, 320, 261, 41)
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QtWidgets.QLineEdit.Password)

        self.confirm = QtWidgets.QLineEdit(self)
        self.confirm.setGeometry(140, 390, 261, 41)
        self.confirm.setPlaceholderText("Confirm Password")
        self.confirm.setEchoMode(QtWidgets.QLineEdit.Password)

        self.btn_signup = QtWidgets.QPushButton("Sign Up", self)
        self.btn_signup.setGeometry(200, 480, 121, 41)

        self.btn_login = QtWidgets.QPushButton("Log In", self)
        self.btn_login.setGeometry(330, 580, 81, 20)

        self.btn_signup.clicked.connect(self.signup)
        self.btn_login.clicked.connect(lambda: self.parent.setCurrentIndex(0))

    def signup(self):
        email = self.email.text()
        password = self.password.text()
        confirm = self.confirm.text()

        if email == "" or password == "":
            QtWidgets.QMessageBox.warning(self, "Error", "Semua data harus diisi")
            return
        if password != confirm:
            QtWidgets.QMessageBox.warning(self, "Error", "Password tidak sama")
            return

        with open("akun.txt", "a") as file:
            file.write(f"{email},{password}\n")

        QtWidgets.QMessageBox.information(self, "Berhasil", "Akun berhasil dibuat")
        self.parent.setCurrentIndex(0)


# ==============================================================================
# TAMPILAN 3: HALAMAN DASHBOARD LOGISTIK (Migrasi Penuh ke PyQt5)
# ==============================================================================
class DashboardWidget(QtWidgets.QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.current_img_path = None
        self.roi = None
        self.cap = None
        self.is_camera_on = False
        self.current_frame = None

        # Setup Layout Utama
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Header
        lbl_header = QtWidgets.QLabel("OPTIMALISASI DISTRIBUSI LOGISTIK HORTIKULTURA")
        lbl_header.setAlignment(QtCore.Qt.AlignCenter)
        lbl_header.setStyleSheet("background-color: #1b5e20; color: white; font-size: 14px; font-weight: bold; padding: 12px;")
        main_layout.addWidget(lbl_header)

        # Kontainer Konten (Kiri & Kanan)
        container = QtWidgets.QHBoxLayout()
        container.setContentsMargins(15, 10, 15, 10)

        # --- PANEL KIRI (Scanner) ---
        frame_kiri = QtWidgets.QGroupBox(" Panel Input Scanner ")
        frame_kiri_layout = QtWidgets.QVBoxLayout(frame_kiri)

        self.cb_komoditas = QtWidgets.QComboBox()
        self.cb_komoditas.addItems(["Wortel", "Cabai", "Brokoli"])
        frame_kiri_layout.addWidget(self.cb_komoditas)

        self.lbl_preview = QtWidgets.QLabel("[ Preview ]")
        self.lbl_preview.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_preview.setStyleSheet("background-color: #e0e0e0; border: 1px solid #bdc3c7; min-height: 240px;")
        frame_kiri_layout.addWidget(self.lbl_preview)

        self.btn_cam = QtWidgets.QPushButton("Buka Kamera")
        self.btn_cam.setStyleSheet("background-color: #1976d2; color: white;")
        self.btn_cam.clicked.connect(self.toggle_camera)
        frame_kiri_layout.addWidget(self.btn_cam)

        btn_browse = QtWidgets.QPushButton("Pilih Foto dari Galeri")
        btn_browse.setStyleSheet("background-color: #ff9800; color: white;")
        btn_browse.clicked.connect(self.browse_file)
        frame_kiri_layout.addWidget(btn_browse)

        btn_roi = QtWidgets.QPushButton("Tandai Area Sayur (ROI)")
        btn_roi.setStyleSheet("background-color: #7b1fa2; color: white;")
        btn_roi.clicked.connect(self.select_roi)
        frame_kiri_layout.addWidget(btn_roi)

        btn_analisis = QtWidgets.QPushButton("Jalankan Analisis")
        btn_analisis.setStyleSheet("background-color: #2e7d32; color: white; font-weight: bold; font-size: 12px; padding: 6px;")
        btn_analisis.clicked.connect(self.process_image)
        frame_kiri_layout.addWidget(btn_analisis)

        container.addWidget(frame_kiri, 1)

        # --- PANEL KANAN (Dashboard) ---
        frame_kanan = QtWidgets.QGroupBox(" Dashboard ")
        frame_kanan_layout = QtWidgets.QVBoxLayout(frame_kanan)

        self.lbl_info_scan = QtWidgets.QLabel(
            "Hasil Pindai Sistem\n====================\n"
            "Komoditas : -\nKondisi   : -\nSisa      : -\nSuhu Simpan : -"
        )
        self.lbl_info_scan.setStyleSheet("font-family: Consolas; font-size: 11px; background-color: #f9f9f9; padding: 10px; border: 1px solid #e0e0e0;")
        frame_kanan_layout.addWidget(self.lbl_info_scan)

        # Tabel Pengganti Treeview (QTableWidget)
        self.table = QtWidgets.QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Nama", "Kondisi", "Sisa", "Suhu"])
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        frame_kanan_layout.addWidget(self.table)

        container.addWidget(frame_kanan, 1)
        main_layout.addLayout(container)

        # Timer untuk Kamera Live
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update_live_camera)
        self.timer.start(15)

    def select_roi(self):
        if not self.current_img_path:
            QtWidgets.QMessageBox.warning(self, "Peringatan", "Pilih foto dulu!")
            return
        img = cv2.imread(self.current_img_path)
        r = cv2.selectROI("Tandai Area Sayur (ENTER utk Simpan)", img, fromCenter=False, showCrosshair=True)
        cv2.destroyWindow("Tandai Area Sayur (ENTER utk Simpan)")
        if r[2] > 0 and r[3] > 0:
            self.roi = r
            QtWidgets.QMessageBox.information(self, "Info", "Area berhasil ditandai!")

    def browse_file(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Pilih Foto", "", "Image Files (*.jpg *.jpeg *.png *.bmp)")
        if path:
            self.current_img_path = path
            self.roi = None
            self.render_preview(path)

    def process_image(self):
        if not self.current_img_path: return
        if not self.roi:
            img = cv2.imread(self.current_img_path)
            self.roi = (0, 0, img.shape[1], img.shape[0])
            
        nama, kondisi, sisa = cek_kondisi_roi(self.current_img_path, self.cb_komoditas.currentText(), self.roi)
        if sisa == -1:
            QtWidgets.QMessageBox.critical(self, "Error", kondisi)
            return
            
        suhu = rekomendasi_suhu(nama)
        text = f"Hasil Pindai Sistem\n====================\nKomoditas   : {nama}\nKondisi     : {kondisi}\nSisa Segar  : {sisa} Hari\nSuhu Simpan : {suhu}"
        self.lbl_info_scan.setText(text)
        
        # Tambah ke Tabel
        row_idx = self.table.rowCount()
        self.table.insertRow(row_idx)
        self.table.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(str(row_idx + 1)))
        self.table.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(nama))
        self.table.setItem(row_idx, 2, QtWidgets.QTableWidgetItem(kondisi))
        self.table.setItem(row_idx, 3, QtWidgets.QTableWidgetItem(f"{sisa} Hari"))
        self.table.setItem(row_idx, 4, QtWidgets.QTableWidgetItem(suhu))

    def toggle_camera(self):
        self.is_camera_on = not self.is_camera_on
        self.btn_cam.setText("Capture" if self.is_camera_on else "Buka Kamera")
        if self.is_camera_on:
            if self.cap is None: self.cap = cv2.VideoCapture(0)
        else:
            if self.current_frame is not None:
                self.current_img_path = "temp_capture.jpg"
                cv2.imwrite(self.current_img_path, self.current_frame)
                self.render_preview(self.current_img_path)

    def update_live_camera(self):
        if self.is_camera_on and self.cap is not None:
            ret, frame = self.cap.read()
            if ret:
                self.current_frame = frame
                frame_rgb = cv2.cvtColor(cv2.flip(frame, 1), cv2.COLOR_BGR2RGB)
                h, w, ch = frame_rgb.shape
                q_img = QtGui.QImage(frame_rgb.data, w, h, ch * w, QtGui.QImage.Format_RGB888)
                pixmap = QtGui.QPixmap.fromImage(q_img).scaled(460, 240, QtCore.Qt.KeepAspectRatio)
                self.lbl_preview.setPixmap(pixmap)

    def render_preview(self, path):
        pixmap = QtGui.QPixmap(path).scaled(460, 240, QtCore.Qt.KeepAspectRatio)
        self.lbl_preview.setPixmap(pixmap)

    def close_camera(self):
        if self.cap is not None:
            self.cap.release()


# ==============================================================================
# CONTROLLER UTAMA (MENGATUR ALUR APLIKASI)
# ==============================================================================
class MainApplication(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistem Logistik Pertanian")
        
        # QStackedWidget sebagai wadah ganti halaman instan
        self.stacked_widget = QtWidgets.QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        # Inisialisasi semua halaman ke dalam memori
        self.page_login = LoginWidget(self.stacked_widget)
        self.page_signup = SignupWidget(self.stacked_widget)
        self.page_dashboard = DashboardWidget(self.stacked_widget)

        # Daftarkan halaman ke stacker
        self.stacked_widget.addWidget(self.page_login)     # Index 0
        self.stacked_widget.addWidget(self.page_signup)    # Index 1
        self.stacked_widget.addWidget(self.page_dashboard) # Index 2

        # Set ukuran default berdasarkan halaman aktif pertama (Login)
        self.set_window_size(0)
        self.stacked_widget.currentChanged.connect(self.set_window_size)

    def set_window_size(self, index):
        if index == 0:
            self.resize(536, 851)
        elif index == 1:
            self.resize(535, 849)
        elif index == 2:
            self.resize(1120, 660)

    def closeEvent(self, event):
        self.page_dashboard.close_camera()
        event.accept()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    main_window = MainApplication()
    main_window.show()
    sys.exit(app.exec_())