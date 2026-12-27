from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from pathlib import Path
from magazine_data import catalog,patch,REL

def groups(k):
 if 'bow' in k:return ('bows',)
 if 'pistol' in k or 'revolver' in k:return ('handguns',)
 if 'combination' in k:return ('rifles','shotguns')
 if 'bow' in k:return ('bows',)
 if 'shotgun' in k:return ('shotguns',)
 if 'rifle' in k or 'muzzleloader' in k:return ('rifles',)
 return ()

class MagazinePage(QWidget):
 def __init__(self):
  super().__init__(); self.original=(Path(__file__).parent/'equipment_data.bin').read_bytes(); self.rows=catalog(self.original); self.edits={}; self.key=None
  l=QVBoxLayout(self); h=QLabel('WEAPONS EDITOR'); h.setObjectName('heading'); l.addWidget(h); l.addWidget(QLabel('Experimental COTW magazine capacity • automatic Steam dropzone installation'))
  self.category=QComboBox(); l.addWidget(self.category)
  for k,n in [('handguns','Pistols'),('rifles','Rifles'),('shotguns','Shotguns')]:self.category.addItem(n,k)
  split=QHBoxLayout(); l.addLayout(split,1); left=QVBoxLayout(); right=QVBoxLayout(); split.addLayout(left,2); split.addLayout(right,3)
  self.search=QLineEdit(); self.search.setPlaceholderText('Search weapons…'); left.addWidget(self.search); self.list=QListWidget(); left.addWidget(self.list,1)
  self.title=QLabel('Select weapon'); self.title.setWordWrap(True); self.title.setStyleSheet('font-size:22px;font-weight:bold;color:#e5a326;padding:12px;background:#16191c;border:1px solid #303438;border-radius:6px;'); right.addWidget(self.title)
  warning=QLabel('WARNING: All revolvers, bows, single-shot and fixed-capacity weapons are excluded.'); warning.setWordWrap(True); warning.setStyleSheet('color:#e5a326;font-weight:bold;'); right.addWidget(warning)
  right.addWidget(QLabel('Magazine Capacity')); grid=QGridLayout(); right.addLayout(grid); self.boxes={}; self.group=QButtonGroup(self); self.group.setExclusive(True)
  for i,n in enumerate(range(5,51,5)):
   cb=QCheckBox(str(n)); cb.setStyleSheet('QCheckBox {spacing:5px;font-weight:bold;} QCheckBox::indicator {width:19px;height:19px;border:2px solid #c5a15c;border-radius:3px;background:#25292b;} QCheckBox::indicator:checked {background:#e5a326;border:2px solid #ffe0a0;} QCheckBox::indicator:disabled {border-color:#555;background:#16191c;}'); self.group.addButton(cb,n); self.boxes[n]=cb; grid.addWidget(cb,i//5,i%5); cb.clicked.connect(lambda checked,v=n:self.change(v))
  self.value=QLabel(); right.addWidget(self.value); right.addStretch()
  for label,fn in [('Reset selected',self.reset),('Install Mods',self.install)]:
   b=QPushButton(label); b.clicked.connect(fn); right.addWidget(b)
  self.status=QLabel(); l.addWidget(self.status); self.list.currentItemChanged.connect(self.select); self.search.textChanged.connect(self.refresh); self.category.currentIndexChanged.connect(self.refresh); self.refresh()
 def label(self,k):
  n=self.rows[k][0]; return n if n and not n.startswith('equipment_') else k.removeprefix('equipment_weapon_').replace('_',' ').title()
 def eligible(self,k):
  return self.rows[k][1]>1 and not any(x in k for x in ('bow','revolver','_ss_','_sbs_','_sxs_','_ou_','combination','muzzleloader'))
 def refresh(self,*_):
  old=self.key; self.list.clear(); q=self.search.text().lower(); cat=self.category.currentData()
  for k in sorted(self.rows,key=lambda k:self.label(k).lower()):
   if not self.eligible(k) or cat not in groups(k) or q not in (self.label(k)+' '+k).lower():continue
   item=QListWidgetItem(self.label(k)+(' *' if k in self.edits else '')); item.setData(Qt.UserRole,k); item.setToolTip(k); self.list.addItem(item)
   if k==old:self.list.setCurrentItem(item)
  self.status.setText(f'{self.list.count()} weapon variants shown • {len(self.edits)} edited')
 def select(self,item,*_):
  self.key=item.data(Qt.UserRole) if item else None; self.show_value()
 def show_value(self):
  k=self.key; self.group.setExclusive(False)
  for cb in self.boxes.values():cb.setChecked(False); cb.setEnabled(bool(k) and self.eligible(k))
  self.group.setExclusive(True)
  if not k:self.title.setText('Select weapon'); self.value.clear(); return
  self.title.setText('EDITING: '+self.label(k)); base=self.rows[k][1]; v=self.edits.get(k,base)
  if v in self.boxes:self.boxes[v].setChecked(True)
  self.value.setText(f'Original: {base} | Selected: {v}'+(' (factory default)' if k not in self.edits else ''))
  self.list.currentItem().setText(self.label(k)+(' *' if k in self.edits else '')); self.status.setText(f'{self.list.count()} weapon variants shown • {len(self.edits)} edited')
 def change(self,v):
  if not self.key or not self.eligible(self.key):return
  if v==self.rows[self.key][1]:self.edits.pop(self.key,None)
  else:self.edits[self.key]=v
  self.show_value()
 def reset(self):
  if self.key:self.edits.pop(self.key,None); self.show_value()
 def install(self):
  try:
   from installer import install
   from install_dialog import install_success
   install({REL:patch(self.original,self.edits)} if self.edits else {},'magazine'); install_success(self)
  except Exception as e:QMessageBox.warning(self,'Installation blocked',str(e))
 def diagnostics(self):
  from weapon_page import AmmoPage
  AmmoPage.diagnostics(self)
