from PyQt5 import QtCore, QtGui, QtWidgets
import sys


class Ui_MainWindow(object):

    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1120, 660)
        MainWindow.setMinimumSize(QtCore.QSize(1120, 660))
        MainWindow.setMaximumSize(QtCore.QSize(1120, 660))

        self.centralwidget = QtWidgets.QWidget(MainWindow)

        # HEADER
        self.label = QtWidgets.QLabel(self.centralwidget)
        self.label.setGeometry(QtCore.QRect(0, 0, 1120, 60))

        font = QtGui.QFont()
        font.setFamily("Segoe UI")
        font.setPointSize(14)
        font.setBold(True)

        self.label.setFont(font)
        self.label.setStyleSheet("""
            background-color: #1b5e20;
            color: white;
        """)
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        self.label.setText("OPTIMALISASI DISTRIBUSI LOGISTIK HORTIKULTURA")

        # PANEL INPUT
        self.groupBox = QtWidgets.QGroupBox("Panel Input Scanner", self.centralwidget)
        self.groupBox.setGeometry(QtCore.QRect(20, 90, 241, 540))

        self.cb_komoditas = QtWidgets.QComboBox(self.groupBox)
        self.cb_komoditas.setGeometry(QtCore.QRect(10, 30, 220, 30))

        self.cb_komoditas.addItems([
            "Wortel",
            "Cabai",
            "Brokoli"
        ])

        self.label_2 = QtWidgets.QLabel("[ Preview ]", self.groupBox)
        self.label_2.setGeometry(QtCore.QRect(10, 80, 220, 150))
        self.label_2.setFrameShape(QtWidgets.QFrame.Box)
        self.label_2.setAlignment(QtCore.Qt.AlignCenter)

        self.btn_camera = QtWidgets.QPushButton(
            "Buka Kamera", self.groupBox)
        self.btn_camera.setGeometry(QtCore.QRect(10, 260, 220, 35))

        self.btn_galeri = QtWidgets.QPushButton(
            "Pilih Foto dari Galeri", self.groupBox)
        self.btn_galeri.setGeometry(QtCore.QRect(10, 310, 220, 35))

        self.btn_tandai_area = QtWidgets.QPushButton(
            "Tandai Area Sayur", self.groupBox)
        self.btn_tandai_area.setGeometry(QtCore.QRect(10, 360, 220, 35))

        self.btn_analisis = QtWidgets.QPushButton(
            "Jalankan Analisis", self.groupBox)
        self.btn_analisis.setGeometry(QtCore.QRect(10, 420, 220, 40))

        # DASHBOARD
        self.groupBox_2 = QtWidgets.QGroupBox("Dashboard", self.centralwidget)
        self.groupBox_2.setGeometry(QtCore.QRect(300, 90, 780, 540))

        self.lbl_info_scan = QtWidgets.QLabel(self.groupBox_2)
        self.lbl_info_scan.setGeometry(QtCore.QRect(10, 30, 760, 120))
        self.lbl_info_scan.setFrameShape(QtWidgets.QFrame.Box)

        self.lbl_info_scan.setText(
            "Hasil Pindai Sistem:\n"
            "------------------------------------\n"
            "Komoditas Terdeteksi : -\n"
            "Kondisi Kematangan  : -\n"
            "Estimasi Sisa Segar : -\n"
            "Suhu Penyimpanan    : -"
        )

        self.tableWidget = QtWidgets.QTableWidget(self.groupBox_2)
        self.tableWidget.setGeometry(QtCore.QRect(10, 170, 760, 350))

        self.tableWidget.setColumnCount(5)

        self.tableWidget.setHorizontalHeaderLabels([
            "ID",
            "Nama Komoditas",
            "Kondisi",
            "Masa Simpan",
            "Suhu"
        ])

        self.tableWidget.horizontalHeader().setSectionResizeMode(
            QtWidgets.QHeaderView.Stretch
        )

        # LOGO
        self.label_logo = QtWidgets.QLabel(self.centralwidget)
        self.label_logo.setGeometry(QtCore.QRect(10, 0, 60, 60))

        pixmap = QtGui.QPixmap("logoALPRO.jpeg")

        if not pixmap.isNull():
            self.label_logo.setPixmap(pixmap)
            self.label_logo.setScaledContents(True)
        else:
            self.label_logo.setText("Logo")

        MainWindow.setCentralWidget(self.centralwidget)

        # KONEKSI TOMBOL
        self.btn_camera.clicked.connect(self.buka_kamera)
        self.btn_galeri.clicked.connect(self.buka_galeri)
        self.btn_tandai_area.clicked.connect(self.tandai_area)
        self.btn_analisis.clicked.connect(self.analisis)

    # =====================
    # FUNGSI
    # =====================

    def buka_kamera(self):
        QtWidgets.QMessageBox.information(
            None,
            "Kamera",
            "Fitur kamera belum diimplementasikan"
        )

    def buka_galeri(self):

        file_name, _ = QtWidgets.QFileDialog.getOpenFileName(
            None,
            "Pilih Gambar",
            "",
            "Images (*.png *.jpg *.jpeg)"
        )

        if file_name:

            self.file_gambar = file_name

            pixmap = QtGui.QPixmap(file_name)

            self.label_2.setPixmap(pixmap)
            self.label_2.setScaledContents(True)

    def tandai_area(self):

        QtWidgets.QMessageBox.information(
            None,
            "Info",
            "Area sayur berhasil ditandai"
        )

    def analisis(self):

        komoditas = self.cb_komoditas.currentText()

        kondisi = "Baik"
        masa_simpan = "7 Hari"
        suhu = "5°C"

        self.lbl_info_scan.setText(
            f"Hasil Pindai Sistem:\n"
            f"------------------------------------\n"
            f"Komoditas Terdeteksi : {komoditas}\n"
            f"Kondisi Kematangan  : {kondisi}\n"
            f"Estimasi Sisa Segar : {masa_simpan}\n"
            f"Suhu Penyimpanan    : {suhu}"
        )

        self.tableWidget.setRowCount(1)

        self.tableWidget.setItem(
            0, 0,
            QtWidgets.QTableWidgetItem("001")
        )

        self.tableWidget.setItem(
            0, 1,
            QtWidgets.QTableWidgetItem(komoditas)
        )

        self.tableWidget.setItem(
            0, 2,
            QtWidgets.QTableWidgetItem(kondisi)
        )

        self.tableWidget.setItem(
            0, 3,
            QtWidgets.QTableWidgetItem(masa_simpan)
        )

        self.tableWidget.setItem(
            0, 4,
            QtWidgets.QTableWidgetItem(suhu)
        )


if __name__ == "__main__":

    app = QtWidgets.QApplication(sys.argv)

    MainWindow = QtWidgets.QMainWindow()

    ui = Ui_MainWindow()
    ui.setupUi(MainWindow)

    MainWindow.show()

    sys.exit(app.exec_())