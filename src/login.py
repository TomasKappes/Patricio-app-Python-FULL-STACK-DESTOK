import sys
import os
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLineEdit, QPushButton,
    QMessageBox, QCheckBox, QVBoxLayout, QFormLayout
)
from PyQt6.QtGui import QIcon
from registro import Registrar_usuarioView
from main import MainWindows
from api_key import ApiConfigWindow, get_api_key


# -------------------- Login --------------------
class Login(QWidget):
    def __init__(self):
        super().__init__()

        #  Ruta base -> carpeta donde está el .exe (o el script si es Python normal)
        base_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        self.db_path = os.path.join(base_dir, "usuarios.db")

        self.inicializar_db()  # Crear DB si no existe
        self.inicializarUI()
    

    # Crear DB automáticamente si no existe
    def inicializar_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT UNIQUE NOT NULL,
                contrasena TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    # UI del login
    def inicializarUI(self):
        self.setGeometry(100, 100, 400, 250)
        self.setWindowTitle('Login')
        self.generarFormulario()
        self.setWindowIcon(QIcon('assets/icon.ico'))
        self.show()

        # Estilos
        self.setStyleSheet("""
            QWidget { background-color: #2c3e50; color: #ecf0f1; font-family: Segoe UI, Arial; font-size: 12pt; }
            QLabel { font-weight: bold; }
            QLineEdit { background-color: #34495e; border: 1px solid #1abc9c; border-radius: 6px; padding: 6px; color: white; }
            QLineEdit:focus { border: 2px solid #16a085; background-color: #3d566e; }
            QCheckBox { spacing: 8px; }
            QPushButton { background-color: #1abc9c; border: none; border-radius: 8px; padding: 8px; font-weight: bold; color: white; }
            QPushButton:hover { background-color: #16a085; }
            QPushButton:pressed { background-color: #0e6655; }
        """)

    # Formulario de login
    def generarFormulario(self):
        self.is_loged = False
        self.user_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        form_layout = QFormLayout()
        form_layout.addRow("Usuario:", self.user_input)
        form_layout.addRow("Password:", self.password_input)

        self.chek_view_password = QCheckBox("Ver contraseña")
        self.chek_view_password.toggled.connect(self.mostrar_contrasena)

        login_button = QPushButton("Login")
        register_button = QPushButton("Register")
        login_button.clicked.connect(self.iniciar_main)
        register_button.clicked.connect(self.registrar_usuario)

        main_layout = QVBoxLayout()
        main_layout.addLayout(form_layout)
        main_layout.addWidget(self.chek_view_password)
        main_layout.addWidget(login_button)
        main_layout.addWidget(register_button)
        self.setLayout(main_layout)

    def mostrar_contrasena(self, clicked):
        self.password_input.setEchoMode(QLineEdit.EchoMode.Normal if clicked else QLineEdit.EchoMode.Password)

    def registrar_usuario(self):
        self.new_user_regiser = Registrar_usuarioView(self.db_path)
        self.new_user_regiser.show()

    # Validación login
    def iniciar_main(self):
        usuario = self.user_input.text().strip()
        contrasena = self.password_input.text().strip()
        if not usuario or not contrasena:
            QMessageBox.warning(self, "Error", "Por favor, completa todos los campos.")
            return

        try:
            conexion = sqlite3.connect(self.db_path)
            cursor = conexion.cursor()
            cursor.execute("SELECT * FROM usuarios WHERE usuario=? AND contrasena=?", (usuario, contrasena))
            resultado = cursor.fetchone()
            conexion.close()

            if resultado:
                QMessageBox.information(self, "Éxito", f"Bienvenido {usuario}")
                self.is_loged = True
                self.close()
                self.open_main_windows()
            else:
                QMessageBox.critical(self, "Error", "Usuario o contraseña incorrectos.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo conectar a la base de datos.\n{str(e)}")

    # Abrir ventana principal
    def open_main_windows(self):
        if not get_api_key():
            self.api_window = ApiConfigWindow()
            self.api_window.destroyed.connect(self.show_main_windows)
            self.api_window.show()
        else:
            self.show_main_windows()

    def show_main_windows(self):
        self.main_windows = MainWindows()
        self.main_windows.show()


# -------------------- Main --------------------
if __name__ == '__main__':
    app = QApplication(sys.argv)
    login_window = Login()
    sys.exit(app.exec())
