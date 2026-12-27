from pathlib import Path
import json
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt,QSize,QTimer
from PySide6.QtGui import QIcon,QPixmap
ROOT=Path(__file__).parent
class GreatOnePage(QWidget):
 def __init__(self):
  super().__init__(); self.active=set(); self.buttons={}; from grind_tracker import Tracker; self.tracker=Tracker(); self.values={}
  data=json.loads((ROOT/'waypoint_data/great_one_species.json').read_text())['reserves']
  names=sorted({n for group in data.values() for n in group})
  outer=QVBoxLayout(self); heading=QLabel('GREAT ONE TRACKER'); heading.setObjectName('heading'); outer.addWidget(heading)
  note=QLabel('Save tracking • + means minimum known harvests, not full lifetime totals'); note.setWordWrap(True); outer.addWidget(note)
  split=QHBoxLayout(); outer.addLayout(split,1)
  scroll=QScrollArea(); scroll.setWidgetResizable(True); split.addWidget(scroll,3)
  panel=QWidget(); grid=QGridLayout(panel); grid.setAlignment(Qt.AlignTop); grid.setSpacing(8); scroll.setWidget(panel)
  group=QButtonGroup(self); group.setExclusive(True)
  aliases={'Grey Wolf':'gray_wolf','Scimitar Horned Oryx':'scimitar_horned_oryx'}
  for i,name in enumerate(names):
   key=aliases.get(name,name.lower().replace(' ','_')); path=ROOT/'wildlife_icons'/(key+'.jpg')
   b=QToolButton(); b.setText(name); b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon); b.setCheckable(True); b.setIcon(QIcon(str(path))); b.setIconSize(QSize(128,90)); b.setMinimumSize(135,125); b.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Fixed)
   b.setStyleSheet('QToolButton {background:#16191c;border:1px solid #303438;border-radius:7px;padding:5px;color:#e8e6e1;} QToolButton:checked {border:2px solid #e5a326;color:#e5a326;} QToolButton:hover {border:1px solid #e5a326;}'); group.addButton(b); grid.addWidget(b,i//3,i%3); self.buttons[name]=b; b.clicked.connect(lambda checked=False,n=name:self.select(n))
  details=QWidget(); details.setMinimumWidth(245); right=QVBoxLayout(details); split.addWidget(details,2)
  self.title=QLabel(); self.title.setObjectName('heading'); self.title.setWordWrap(True); right.addWidget(self.title)
  self.status=QLabel(); right.addWidget(self.status)
  self.toggle=QPushButton(); self.toggle.clicked.connect(self.toggle_preview); right.addWidget(self.toggle)
  imp=QPushButton("Import Lifetime Harvests"); imp.clicked.connect(self.import_history); right.addWidget(imp)
  reset=QPushButton("Reset Current Grind"); reset.clicked.connect(self.reset_grind); right.addWidget(reset)
  form=QFormLayout(); right.addLayout(form)
  for label in ('Lifetime harvests','Current grind','Great Ones','Bronze','Silver','Gold','Diamond','Session harvests','Harvests per hour'):
   v=QLabel('—'); v.setStyleSheet('color:#e5a326;font-weight:bold;'); form.addRow(label,v); self.values[label]=v
  rare=QLabel('RARE & VERY RARE HARVESTS'); rare.setStyleSheet('color:#e5a326;font-weight:bold;'); right.addWidget(rare); right.addWidget(QLabel('Fabled Speckled Moose recognized; other variants and medals pending.')); right.addStretch()
  self.buttons[names[0]].setChecked(True); self.select(names[0]); self.timer=QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(5000); self.refresh()
 def select(self,name):
  self.current=name; self.title.setText(name); enabled=name in self.active; self.status.setText(('Tracking active' if enabled else 'Tracking inactive')+' • '+self.tracker.message); self.status.setWordWrap(True); self.toggle.setText('Stop tracker' if enabled else 'Activate tracker'); self.values['Lifetime harvests'].setText(self.tracker.count_label(name)); self.values['Great Ones'].setText(str(self.tracker.great_ones(name))+'+'); self.values['Current grind'].setText(str(self.tracker.grind(name))); self.values['Session harvests'].setText(str(self.tracker.session[name]))
 def refresh(self):
  try:
   self.tracker.poll(); self.active=self.tracker.active
  except Exception as e: self.tracker.message='Read error: '+str(e)
  for n,b in self.buttons.items(): b.setText(n+('  ●' if n in self.active else ''))
  self.select(self.current)
 def import_history(self):
  try:
   if not self.tracker.import_lifetime(): raise ValueError('No readable harvest log')
   self.refresh(); QMessageBox.information(self,'Lifetime harvests','Recognized recent harvests imported. Full lifetime totals are unavailable. Grind counters unchanged.')
  except Exception as e: QMessageBox.warning(self,'Import failed',str(e))
 def reset_grind(self):
  if QMessageBox.question(self,'Reset grind','Reset current grind for '+self.current+'? Lifetime totals stay unchanged.')!=QMessageBox.Yes:return
  try:
   if not self.tracker.reset_grind(self.current): raise ValueError('No readable harvest log')
   self.refresh()
  except Exception as e: QMessageBox.warning(self,'Reset failed',str(e))
 def toggle_preview(self):
  try: self.tracker.toggle(self.current)
  except Exception as e: self.tracker.message='Tracker error: '+str(e)
  self.refresh()
class AnimalsTabs(QWidget):
 def __init__(self,animals):
  super().__init__(); layout=QVBoxLayout(self); nav=QHBoxLayout(); layout.addLayout(nav); self.pages=QStackedWidget(); layout.addWidget(self.pages,1); self.pages.addWidget(animals); self.great=GreatOnePage(); self.pages.addWidget(self.great); animals.tracker=self.great.tracker; self.great.timer.timeout.connect(animals.update_kills); animals.update_kills(); group=QButtonGroup(self); group.setExclusive(True)
  for i,label in enumerate(('Population / Rarity','Great One Tracker')):
   b=QPushButton(label); b.setCheckable(True); b.setStyleSheet('QPushButton:checked {background:#e5a326;color:#0b0d0e;font-weight:bold;}'); group.addButton(b,i); nav.addWidget(b); b.clicked.connect(lambda checked,index=i:self.pages.setCurrentIndex(index)); b.setChecked(i==0)
