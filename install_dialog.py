from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt

def install_success(parent):
    dialog=QDialog(parent)
    dialog.setWindowTitle('Yoqie’s Mod Builder')
    dialog.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
    dialog.setStyleSheet('QDialog {background:#16191c;border:2px solid #e5a326;} QLabel {background:transparent;color:#e8e6e1;font-size:17px;font-weight:bold;} QPushButton {background:#e5a326;color:#111;font-weight:bold;border-radius:5px;padding:9px;}')
    layout=QVBoxLayout(dialog); layout.setContentsMargins(28,24,28,24); layout.setSpacing(20)
    label=QLabel('Dropzone Install Success'); label.setAlignment(Qt.AlignCenter); layout.addWidget(label)
    button=QPushButton('OK'); button.setDefault(True); button.clicked.connect(dialog.accept); layout.addWidget(button)
    dialog.exec()
