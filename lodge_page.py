from PySide6.QtWidgets import *
from lodge_data import payload

class LodgePage(QWidget):
 def __init__(self):
  super().__init__()
  layout=QVBoxLayout(self)
  heading=QLabel('TROPHY LODGES'); heading.setObjectName('heading'); layout.addWidget(heading)
  for title,description,scope in (
   ('Unlimited Trophy Lodges','Remove the default lodge creation limit.','lodge_limit'),
   ('Legacy placement cleanup','Remove old Any Mount Anywhere overrides if previously installed.','lodge_mount')):
   group=QGroupBox(title); box=QVBoxLayout(group)
   note=QLabel(description); note.setWordWrap(True); box.addWidget(note)
   buttons=QHBoxLayout(); box.addLayout(buttons)
   install=QPushButton('Install'); install.setObjectName('export'); buttons.addWidget(install)
   if scope=='lodge_mount':install.hide()
   uninstall=QPushButton('Uninstall'); buttons.addWidget(uninstall)
   install.clicked.connect(lambda checked=False,s=scope:self.apply(s,True))
   uninstall.clicked.connect(lambda checked=False,s=scope:self.apply(s,False))
   layout.addWidget(group)
  note=QLabel('Experimental reference overrides. Current game compatibility is unverified. Back up your saves and close COTW before installing or uninstalling. Each option manages only its own files.'); note.setWordWrap(True); layout.addWidget(note)
  layout.addStretch()
 def apply(self,scope,enabled):
  try:
   if enabled and scope=='lodge_mount':raise ValueError('Placement disabled pending validation.')
   from installer import install
   from install_dialog import install_success
   install(payload(enabled and scope=='lodge_limit',enabled and scope=='lodge_mount'),scope)
   if enabled: install_success(self)
   else: QMessageBox.information(self,'Trophy Lodges','Mod uninstalled successfully.')
  except Exception as e: QMessageBox.warning(self,'Installation blocked',str(e))
