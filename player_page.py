from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from slider_control import ValueSlider
from player_data import catalog,payload
import player_reference as ref
from installer import install
from install_dialog import install_success
class PlayerPage(QWidget):
 def __init__(self):
  super().__init__();self.mode='Perks';self.edits={};self.rows=catalog() 
  l=QVBoxLayout(self);h=QLabel('PERKS / SKILLS');h.setObjectName('heading');l.addWidget(h)
  bar=QHBoxLayout();l.addLayout(bar);self.tabs={}
  for mode in self.rows:
   b=QPushButton(mode);b.clicked.connect(lambda checked=False,m=mode:self.select_mode(m));bar.addWidget(b);self.tabs[mode]=b
  split=QHBoxLayout();l.addLayout(split,1);self.list_scroll=QScrollArea();self.list_scroll.setWidgetResizable(True);self.list_scroll.setMinimumWidth(250);split.addWidget(self.list_scroll,1);self.detail_scroll=QScrollArea();self.detail_scroll.setWidgetResizable(True);split.addWidget(self.detail_scroll,2)
  note=QLabel('Changes modify ability effects; most still require unlocking the corresponding skill or perk in-game.');note.setWordWrap(True);l.addWidget(note)
  bar=QHBoxLayout();l.addLayout(bar)
  for name,fn in [('Reset All',self.reset_all),('Uninstall Mods',self.uninstall),('Install Mods',self.apply)]:
   b=QPushButton(name);b.clicked.connect(fn);bar.addWidget(b)
   if name=='Install Mods':b.setObjectName('export')
  self.select_mode('Perks')
 def select_mode(self,mode):
  self.mode=mode
  for m,b in self.tabs.items():b.setObjectName('active' if m==mode else 'nav');b.style().unpolish(b);b.style().polish(b)
  w=QWidget();l=QVBoxLayout(w);self.buttons={};last=None
  for row in self.rows[mode]:
   group,name,key,opts=row
   if group!=last:l.addWidget(QLabel(group.upper()));last=group
   b=QPushButton(ref.format_shorthand(name) if name=='IOHWIR' else name);b.setStyleSheet('QPushButton {border-radius:14px;text-align:left;padding:9px;}');b.clicked.connect(lambda checked=False,r=row:self.select(r));l.addWidget(b);self.buttons[key]=b
  l.addStretch();self.list_scroll.setWidget(w);self.select(self.rows[mode][0])
 def select(self,row):
  self.current=row;group,name,key,opts=row
  for k,b in self.buttons.items():b.setStyleSheet('QPushButton {border-radius:14px;text-align:left;padding:9px;'+('background:#e5a326;color:#111;font-weight:bold;' if k==key else '')+'}')
  w=QWidget();l=QVBoxLayout(w);h=QLabel(ref.format_shorthand(name) if name=='IOHWIR' else name);h.setObjectName('heading');l.addWidget(h)
  desc=QLabel(ref.DESCRIPTIONS.get(name,'Reduces the points required to unlock skill tiers.'));desc.setWordWrap(True);l.addWidget(desc)
  if name in ref.NOTES:l.addWidget(QLabel(ref.NOTES[name]))
  values=self.edits.setdefault(key,{ref.name_to_key(o['name']):o['default'] for o in opts})
  for o in opts:
   k=ref.name_to_key(o['name']);l.addWidget(QLabel(o['name']))
   if o.get('style')=='boolean':
    control=QCheckBox('Enabled');control.setChecked(values[k]);control.toggled.connect(lambda v,k=k:values.__setitem__(k,v))
   else:
    control=ValueSlider(o['min'],o['max'],values[k],o.get('increment',1));control.slider.valueChanged.connect(lambda v,k=k,c=control:values.__setitem__(k,c.value()))
   l.addWidget(control)
   if o.get('note'):
    n=QLabel(o['note']);n.setWordWrap(True);l.addWidget(n)
  b=QPushButton('Reset to Default');b.clicked.connect(self.reset_current);l.addWidget(b);l.addStretch();self.detail_scroll.setWidget(w)
 def reset_current(self):
  self.edits.pop(self.current[2],None);self.select(self.current)
 def reset_all(self):
  self.edits.clear();self.select(self.current)
 def apply(self):
  try:
   data=payload(self.edits)
   if not data:QMessageBox.information(self,'Perks / Skills','No changed settings. Use Uninstall Mods to remove installed changes.');return
   install(data,'player');install_success(self)
  except Exception as e:QMessageBox.critical(self,'Installation failed',str(e))
 def uninstall(self):
  try:install({},'player');QMessageBox.information(self,'Perks / Skills','Player mods removed.')
  except Exception as e:QMessageBox.critical(self,'Uninstall failed',str(e))
