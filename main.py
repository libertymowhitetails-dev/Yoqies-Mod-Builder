import os
os.environ.setdefault("NUMBA_DISABLE_JIT","1")
from pathlib import Path
ROOT = Path(__file__).resolve().parent
VERSION = "1.0.0-rc1"
from population_page import PopulationPage
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt,QSize,QRect
from PySide6.QtGui import QColor,QPixmap,QDesktopServices,QIcon,QPainter,QFont
from PySide6.QtCore import QUrl
class Banner(QLabel):
 def __init__(self):
  super().__init__(); self.art=QPixmap(str(ROOT/'header.png')); self.setFixedHeight(175)
 def resizeEvent(self,event):
  self.setFixedHeight(max(100,min(220,round(self.width()*205/1671))))
  super().resizeEvent(event)
 def paintEvent(self,event):
  painter=QPainter(self); painter.fillRect(self.rect(),QColor('#0b0d0e'))
  if not self.art.isNull():
   scaled=self.art.scaled(self.size(),Qt.KeepAspectRatio,Qt.SmoothTransformation)
   painter.drawPixmap((self.width()-scaled.width())//2,(self.height()-scaled.height())//2,scaled)
  painter.end()
class Window(QMainWindow):
 def __init__(self):
  super().__init__(); self.setWindowTitle("Yoqie's Mod Builder — COTW v1.0.0-rc1"); self.resize(1450,850); self.setMinimumSize(1000,620)
  w=QWidget(); self.setCentralWidget(w); l=QVBoxLayout(w); l.setSpacing(9); l.addWidget(Banner())
  nav=QHBoxLayout(); l.addLayout(nav); self.nav_buttons={}; self.nav_icons={}; self.pages=QStackedWidget(); l.addWidget(self.pages,1); self.weapon_page=None; self.population_page=None
  from animals_page import AnimalsPage
  from gameplay_page import GameplayPage
  from great_one_page import AnimalsTabs
  self.animals_page=AnimalsPage();self.animals_tabs=AnimalsTabs(self.animals_page);self.pages.addWidget(self.animals_tabs)
  self.gameplay_page=GameplayPage(self.animals_page); self.pages.addWidget(self.gameplay_page)
  self.animals_page.apply.clicked.connect(self.gameplay_page.install)
  self.animals_page.apply_population.clicked.connect(self.install_animals)
  for name,fn,icon in [('Animals',self.show_animals,'paw'),('Population scanner',self.population_settings,'scan'),('Weapons/Ammo',self.weapon_settings,'crosshair'),('Deployables',self.deployable_settings,'tent'),('Trophy Lodges',self.lodge_settings,'trophy'),('Gameplay',self.gameplay_settings,'sliders'),('Perks/Skills',self.player_settings,'player'),('Settings',self.settings_page_show,'gear')]:
   b=self.button(nav,name,fn);self.nav_icons[name]=(QIcon(str(ROOT/'tab_icons'/(icon+'.svg'))),QIcon(str(ROOT/'tab_icons'/(icon+'_active.svg'))));b.setIcon(self.nav_icons[name][0]);b.setIconSize(QSize(19,19));self.nav_buttons[name]=b
  self.show_animals()
 def player_settings(self):
  if not hasattr(self,"player_page"):
   from player_page import PlayerPage
   self.player_page=PlayerPage();self.pages.addWidget(self.player_page)
  self.switch_page(self.pages.indexOf(self.player_page),"Perks/Skills")
 def install_animals(self):
  if not hasattr(self,"deployable_page"):
   from deployable_page import DeployablePage
   self.deployable_page=DeployablePage(self.animals_page);self.pages.addWidget(self.deployable_page)
  self.deployable_page.install()
 def gameplay_settings(self):
  self.switch_page(self.pages.indexOf(self.gameplay_page),'Gameplay')
 def button(self,layout,name,fn):
  b=QPushButton(name); b.clicked.connect(lambda checked=False:fn()); layout.addWidget(b); return b
 def error(self,e):QMessageBox.critical(self,'Error',str(e))
 def switch_page(self,index,name):
  self.pages.setCurrentIndex(index)
  for key,b in self.nav_buttons.items():
   b.setIcon(self.nav_icons[key][1 if key==name else 0]); b.setObjectName('active' if key==name else 'nav'); b.style().unpolish(b); b.style().polish(b); b.update()
 def show_animals(self):
  self.switch_page(self.pages.indexOf(self.animals_tabs),'Animals')
 def population_settings(self):
  if self.population_page is None:
   self.population_page=PopulationPage(); self.pages.addWidget(self.population_page)
  self.switch_page(self.pages.indexOf(self.population_page),'Population scanner')
 def weapon_settings(self):
  if self.weapon_page is None:
   from weapon_page import WeaponPage
   self.weapon_page=WeaponPage(); self.pages.addWidget(self.weapon_page)
  self.switch_page(self.pages.indexOf(self.weapon_page),'Weapons/Ammo')
 def deployable_settings(self):
  if not hasattr(self,'deployable_page'):
   from deployable_page import DeployablePage
   self.deployable_page=DeployablePage(self.animals_page); self.pages.addWidget(self.deployable_page)
  self.switch_page(self.pages.indexOf(self.deployable_page),'Deployables')
 def lodge_settings(self):
  if not hasattr(self,"lodge_page"):
   from lodge_page import LodgePage
   self.lodge_page=LodgePage(); self.pages.addWidget(self.lodge_page)
  self.switch_page(self.pages.indexOf(self.lodge_page),"Trophy Lodges")
 def settings_page_show(self):
  if not hasattr(self,'settings_page'):
   self.settings_page=QWidget(); l=QVBoxLayout(self.settings_page); h=QLabel('SETTINGS'); h.setObjectName('heading'); l.addWidget(h)
   from detection import detect
   self.game_path_label=QLabel(); l.addWidget(self.game_path_label)
   def refresh_path():
    self.game_path_label.setText('Game directory: '+str(detect()[1] or 'Not detected'))
   self.button(l,'Refresh game detection',refresh_path)
   from weapon_page import AmmoPage
   self.button(l,'Dropzone Diagnostics',lambda:AmmoPage.diagnostics(self))
   self.button(l,'Remove legacy fur overrides',self.uninstall_fur)
   self.button(l,'About',lambda:QMessageBox.information(self,'About',"Developed by Yoqie • Unofficial toolkit • v1.0.0-rc1")); l.addStretch(); self.pages.addWidget(self.settings_page)
   refresh_path()
  self.switch_page(self.pages.indexOf(self.settings_page),'Settings')
 def uninstall_fur(self):
  try:
   from installer import install
   install({},'fur'); QMessageBox.information(self,'Fur mods','Fur overrides removed.')
  except Exception as e:self.error(e)
if __name__=='__main__':
 app=QApplication([]); app.setStyle('Fusion'); app.setStyleSheet('''QWidget {background:#0b0d0e;color:#e8e4da;font-family:Segoe UI;font-size:13px;} QLabel#heading {color:#e2ae55;font-size:19px;font-weight:bold;} QPushButton {background:#202326;border:1px solid #303438;border-radius:6px;padding:9px;} QPushButton:hover {background:#65491e;border-color:#d5a34b;} QListWidget,QTableWidget,QLineEdit {background:#16191c;border:1px solid #303438;border-radius:5px;selection-background-color:#79531e;} QListWidget::item {padding:8px;} QHeaderView::section {background:#202326;color:#e5b65e;padding:7px;border:0;} QScrollBar:vertical {background:#16191c;width:9px;} QScrollBar::handle:vertical {background:#45494d;min-height:25px;border-radius:4px;} QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0;} QPushButton#active,QPushButton#export {background:#e5a326;color:#111111;font-weight:bold;border:1px solid #e5a326;} QPushButton#active:hover,QPushButton#export:hover {background:#ffc65b;} QProgressBar {background:#24282b;border:1px solid #303438;border-radius:4px;text-align:center;color:#ffffff;font-weight:bold;} QProgressBar::chunk {background:#9b6819;border-radius:3px;} QTableWidget {alternate-background-color:#1b1e20;gridline-color:#303438;} QListWidget::item:selected {background:#5c4019;color:#ffd58a;border:1px solid #d5a34b;border-radius:5px;} QListWidget::item:hover:!selected {background:#25292b;} '''); win=Window(); win.show(); app.exec()
