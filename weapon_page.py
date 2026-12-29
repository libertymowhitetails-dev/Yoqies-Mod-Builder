from asset_store import AssetArchive
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from pathlib import Path
import zipfile, math, json
AMMO_NAMES = json.loads((Path(__file__).parent / "ammo_names.json").read_text(encoding="utf-8"))
from ammo_data import fields, patch, classes, patch_classes

CATEGORIES = [("bows", "Bows"), ("handguns", "Pistols"), ("rifles", "Rifles"), ("shotguns", "Shotguns")]
def category(n):
 parent=Path(n).parent.name
 return parent if parent in dict(CATEGORIES) else "other"
def ammo_label(n):
 return AMMO_NAMES[Path(n).stem.removeprefix("equipment_ammo_")]

class AmmoPage(QWidget):
 def __init__(self):
  super().__init__(); self.original={}; self.edits={}; self.current=None
  layout=QVBoxLayout(self); heading=QLabel('AMMO EDITOR'); heading.setObjectName('heading'); layout.addWidget(heading)
  layout.addWidget(QLabel('Experimental COTW ammunition tuning • automatic Steam dropzone installation'))
  split=QHBoxLayout(); layout.addLayout(split,1); left=QVBoxLayout(); right=QVBoxLayout(); split.addLayout(left,2); split.addLayout(right,3)
  self.search=QLineEdit(); self.search.setPlaceholderText('Search ammunition…'); left.addWidget(self.search); self.category=QComboBox(); 
  for key,label in CATEGORIES:self.category.addItem(label,key)
  layout.insertWidget(2,self.category); self.list=QListWidget(); left.addWidget(self.list); self.category.currentIndexChanged.connect(self.refresh)
  self.title=QLabel('Select ammunition'); self.title.setWordWrap(True); self.title.setStyleSheet('font-size:22px;font-weight:bold;color:#e5a326;padding:12px;background:#16191c;border:1px solid #303438;border-radius:6px;'); right.addWidget(self.title); form=QFormLayout(); right.addLayout(form); self.inputs={}; self.values={}; self.scales={}; self.original_values={}
  for key,label in [('kinetic_energy','Kinetic energy'),('projectile_penetration','Penetration'),('projectile_expansion_rate','Projectile expansion'),('projectiles_per_shot','Projectiles per shot')]:
   e=QSlider(Qt.Horizontal); e.setMinimumWidth(150); e.setStyleSheet('QSlider {background:transparent;margin:5px;} QSlider::groove:horizontal {height:6px;background:#303438;border-radius:3px;} QSlider::sub-page:horizontal {background:#e5a326;border-radius:3px;} QSlider::handle:horizontal {background:#ffd58a;width:14px;margin:-5px 0;border-radius:7px;}'); self.inputs[key]=e
   value=QLabel('—'); value.setMinimumWidth(85); self.values[key]=value; row=QHBoxLayout(); row.addWidget(e,1); row.addWidget(value); form.addRow(label,row); e.setEnabled(False)
   e.valueChanged.connect(lambda pos,k=key:self.slider_changed(k,pos))
  self.class_boxes=[]; cr=QHBoxLayout()
  for i in range(1,10):
   cb=QCheckBox(str(i)); cb.setStyleSheet("QCheckBox {spacing:5px;font-weight:bold;} QCheckBox::indicator {width:19px;height:19px;border:2px solid #c5a15c;border-radius:3px;background:#25292b;} QCheckBox::indicator:checked {background:#e5a326;border:2px solid #ffe0a0;} QCheckBox::indicator:disabled {border-color:#555;background:#16191c;}"); cb.setEnabled(False); self.class_boxes.append(cb); cr.addWidget(cb)
  form.addRow('Animal classes',cr); right.addWidget(QLabel('100% = original value. Nonpositive defaults use an experimental absolute override.')); right.addStretch()
  for label,fn in [('Apply changes',self.apply),('Reset selected',self.reset),('Install Mods',self.export)]:
   b=QPushButton(label); b.clicked.connect(fn); right.addWidget(b)
  self.status=QLabel(); layout.addWidget(self.status); self.search.textChanged.connect(self.refresh); self.list.currentItemChanged.connect(self.select)
  try:
   with AssetArchive(Path(__file__).parent/'ammo_assets.zip') as z:
    self.original={n:z.read(n) for n in z.namelist() if n.endswith('.ammotunec')}
   self.weapons=(Path(__file__).parent/'weapon_catalog.txt').read_text().splitlines(); self.refresh(); self.status.setText(f'{len(self.original)} ammunition files loaded')
  except Exception as e:self.status.setText(str(e))
 def refresh(self,*_):
  previous=self.current; self.list.clear(); selected=self.category.currentData(); query=self.search.text().lower()
  for key,heading in CATEGORIES:
   if selected not in ('all',key):continue
   names=sorted((n for n in self.original if category(n)==key and query in (ammo_label(n)+' '+n+' '+heading).lower()),key=ammo_label)
   if not names:continue
   header=QListWidgetItem(f'{heading.upper()}  ·  {len(names)}'); header.setFlags(Qt.NoItemFlags); header.setForeground(__import__('PySide6.QtGui',fromlist=['QColor']).QColor('#e5a326')); font=header.font(); font.setBold(True); header.setFont(font); self.list.addItem(header)
   for n in names:
    item=QListWidgetItem(ammo_label(n)+(' *' if n in self.edits else '')); item.setData(Qt.UserRole,n); item.setToolTip(n); self.list.addItem(item)
    if n==previous:self.list.setCurrentItem(item)
 def select(self,item,*_):
  self.current=item.data(Qt.UserRole) if item else None
  for cb in self.class_boxes:cb.setEnabled(bool(self.current)); cb.setChecked(False)
  for k,e in self.inputs.items():e.setEnabled(bool(self.current)); self.values[k].setText('—')
  if not self.current:
   self.title.setText("Select ammunition"); self.title.setToolTip(""); return
  self.title.setText("EDITING: " + ammo_label(self.current)); self.title.setToolTip(self.current)
  self.original_values={}
  current=self.edits.get(self.current,self.original[self.current]); defaults=fields(self.original[self.current])
  for i,cb in enumerate(self.class_boxes,1):cb.setChecked(i in classes(current))
  for k,(_,_,v) in fields(current).items():
   base=defaults[k][2]; self.original_values[k]=(base,v); e=self.inputs[k]; e.blockSignals(True)
   hi=math.floor(25500/base) if k=='projectiles_per_shot' and base else 1000
   lo=math.ceil(100/base) if k=='projectiles_per_shot' and base else 0
   e.setRange(lo,max(100,hi)); e.setValue(round(v/base*100) if base>0 else (100 if v==base else round(v)+101)); e.setEnabled(True); e.blockSignals(False); self.slider_changed(k,e.value())
 def slider_value(self,k):
  base,v=self.original_values[k]; pos=self.inputs[k].value(); value=base*pos/100
  if base<=0:return base if pos==100 else max(0,pos-101)
  return max(1,min(255,round(value))) if k=='projectiles_per_shot' else value
 def slider_changed(self,k,pos):
  if k in self.original_values:
   base,_=self.original_values[k]; self.values[k].setText(f'{pos:,}%' if base>0 else ('Default' if pos==100 else f'{max(0,pos-101)} raw'))
 def apply(self):
  if not self.current:return
  try:
   b=self.original[self.current]; old=fields(b); values={k:self.slider_value(k) for k in self.inputs}; changed={k:v for k,v in values.items() if v!=old[k][2]}; out=patch_classes(patch(b,changed),[i for i,cb in enumerate(self.class_boxes,1) if cb.isChecked()])
   if out==b:self.edits.pop(self.current,None)
   else:self.edits[self.current]=out
   self.status.setText(f'{len(self.edits)} modified ammunition files'); self.list.currentItem().setText(ammo_label(self.current)+(' *' if self.current in self.edits else ''))
  except Exception as e:QMessageBox.warning(self,'Invalid edit',str(e))
 def reset(self):
  if self.current:self.edits.pop(self.current,None); self.select(self.list.currentItem()); self.list.currentItem().setText(ammo_label(self.current)); self.status.setText(f'{len(self.edits)} modified ammunition files')
 def diagnostics(self):
  try:
   from diagnostics import report
   d=QDialog(self); d.setWindowTitle("Dropzone Diagnostics"); d.resize(850,550); l=QVBoxLayout(d); t=QPlainTextEdit(report()); t.setReadOnly(True); l.addWidget(t); b=QPushButton("Copy report"); b.clicked.connect(lambda: QApplication.clipboard().setText(t.toPlainText())); l.addWidget(b); b=QPushButton("Close"); b.clicked.connect(d.accept); l.addWidget(b); d.exec()
  except Exception as e: QMessageBox.warning(self,"Diagnostics",str(e))
 def export(self):
  try:
   from installer import install
   if self.current: self.apply()
   from entity_ammo import payload
   dest=install(payload(self.edits,self.original),'ammo')
   self.status.setText('Installed ammunition mods: '+str(dest))
   from install_dialog import install_success
   install_success(self)
  except Exception as e:QMessageBox.warning(self,'Installation blocked',str(e))

class WeaponPage(QWidget):
 def __init__(self):
  super().__init__(); from magazine_page import MagazinePage
  layout=QVBoxLayout(self); nav=QHBoxLayout(); layout.addLayout(nav)
  self.pages=QStackedWidget(); layout.addWidget(self.pages,1)
  self.pages.addWidget(AmmoPage()); self.pages.addWidget(MagazinePage())
  group=QButtonGroup(self); group.setExclusive(True)
  for i,label in enumerate(('Ammo','Weapons')):
   b=QPushButton(label); b.setCheckable(True); b.setStyleSheet('QPushButton:checked {background:#e5a326;color:#0b0d0e;font-weight:bold;}'); group.addButton(b,i); nav.addWidget(b); b.clicked.connect(lambda checked,index=i:self.pages.setCurrentIndex(index)); b.setChecked(i==0)
