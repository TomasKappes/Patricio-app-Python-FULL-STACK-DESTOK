from PyQt6.QtWidgets import QDialog, QLineEdit, QMessageBox, QPushButton, QFormLayout, QVBoxLayout, QHBoxLayout
from PyQt6.QtGui import QIcon
import sqlite3
import sys
import os

#creamos refigistro con sun metodos
class Registrar_usuarioView(QDialog):
    def __init__(self, db_path):
        super().__init__()
        self.setModal(True)
        self.db_path = db_path
        self.generar_formulario()
#genera el formulario de registro
    def generar_formulario(self):
        self.setWindowTitle('Registro de usuario')
        self.resize(380, 220)
        self.setWindowIcon(QIcon('assets/icon.png'))


        self.user_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input2 = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input2.setEchoMode(QLineEdit.EchoMode.Password)

        form_layout = QFormLayout()
        form_layout.addRow("Usuario:", self.user_input)
        form_layout.addRow("Contraseña:", self.password_input)
        form_layout.addRow("Repetir Contraseña:", self.password_input2)

        create_button = QPushButton("Crear")
        cancel_button = QPushButton("Cancelar")
        create_button.clicked.connect(self.crear_usuario)
        cancel_button.clicked.connect(self.close)

        button_layout = QHBoxLayout()
        button_layout.addWidget(create_button)
        button_layout.addWidget(cancel_button)

        main_layout = QVBoxLayout()
        main_layout.addLayout(form_layout)
        main_layout.addLayout(button_layout)
        self.setLayout(main_layout)

        self.setStyleSheet("""
            QWidget { background-color: #2c3e50; color: #ecf0f1; font-family: Segoe UI, Arial; font-size: 11pt; }
            QLineEdit { background-color: #34495e; border: 1px solid #1abc9c; border-radius: 6px; padding: 5px; color: white; }
            QLineEdit:focus { border: 2px solid #16a085; background-color: #3d566e; }
            QPushButton { background-color: #1abc9c; border: none; border-radius: 8px; padding: 6px; font-weight: bold; color: white; }
            QPushButton:hover { background-color: #16a085; }
            QPushButton:pressed { background-color: #0e6655; }
        """)

#crea el usuario y lo guarda en DB
    def crear_usuario(self):
        usuario = self.user_input.text().strip()
        pass1 = self.password_input.text()
        pass2 = self.password_input2.text()

        if not usuario or not pass1 or not pass2:
            QMessageBox.warning(self, "Error", "Todos los campos son obligatorios")
            return
        if pass1 != pass2:
            QMessageBox.warning(self, "Error", "Las contraseñas no coinciden")
            return

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO usuarios (usuario, contrasena) VALUES (?, ?)", (usuario, pass1))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Éxito", "Usuario registrado correctamente")
            self.close()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Error", "El usuario ya existe")
