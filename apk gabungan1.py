from PyQt5 import QtWidgets, QtCore, QtGui
import sys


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
        username = self.username.text()
        password = self.password.text()

        try:
            with open("akun.txt", "r") as file:
                akun = file.readlines()

            for data in akun:
                email, pw = data.strip().split(",")

                if username == email and password == pw:
                    QtWidgets.QMessageBox.information(
                        self,
                        "Berhasil",
                        "Login Berhasil"
                    )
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

        with open("akun.txt", "a") as file:
            file.write(f"{email},{password}\n")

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


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)


    window = LoginWindow()
    window.show()

    sys.exit(app.exec_())