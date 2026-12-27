from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from slider_control import ValueSlider
class GameplayPage(QWidget):
 def __init__(self,animals):
  super().__init__(); self.animals=animals; l=QVBoxLayout(self); h=QLabel('GAMEPLAY MODIFICATIONS');h.setObjectName('heading');l.addWidget(h)
  note=QLabel('Experimental reference-based mods. Single player only. Start with 500m and low population multipliers. Scanner uses installed fur weights where reference mappings match.');note.setWordWrap(True);l.addWidget(note)
  form=QFormLayout();l.addLayout(form);self.render=self.bubbles(form,'Animal render distance',['Default','500 m','750 m','1000 m'])
  self.xp=self.spin(form,'XP multiplier',.1,20,1,.1);self.cash=self.spin(form,'Money multiplier',.1,20,1,.1)
  self.lures={}
  for key,label,minimum in [('remote','Remote caller',200),('handheld','Handheld caller',150),('scent','Scent',200),('decoy','Decoy',500),('feeder','Feeder',400)]:
   w=ValueSlider(0,990,0,10,' m',True);form.addRow(label+' range (m)',w);self.lures[key]=w
  self.intro=self.bubbles(form,'Skip intro logos',['Disabled','Enabled']);self.scopes=self.bubbles(form,'Clean scopes & lenses',['Disabled','Enabled']);l.addStretch()
  for text,fn in [('Install Gameplay Mods',self.install),('Uninstall Gameplay Mods',self.remove)]:
   b=QPushButton(text);b.clicked.connect(fn);l.addWidget(b)
 def bubbles(self,form,label,options):
  group=QButtonGroup(self);group.setExclusive(True);row=QHBoxLayout()
  for i,text in enumerate(options):
   b=QPushButton(text);b.setCheckable(True);b.setStyleSheet('QPushButton {border-radius:11px;padding:2px 8px;background:#16191c;} QPushButton:checked {background:#e5a326;color:#111;font-weight:bold;}');b.setFixedSize(82,26);group.addButton(b,i);row.addWidget(b);b.setChecked(i==0)
  row.addStretch(1);form.addRow(label,row);return group
 def spin(self,form,label,lo,hi,value,step,decimals=1):
  w=ValueSlider(lo,hi,value,step,'x');form.addRow(label,w);return w
 def install(self):
  try:
   from installer import install
   from gameplay_data import payload
   from install_dialog import install_success
   if QMessageBox.question(self,'Experimental gameplay','Activate the selected reserve rarity profile GLOBALLY and replace the shared gameplay/rarity mod group? Re-select any settings from earlier sessions first. Close the game first. Back up saves. High render distance may crash.')!=QMessageBox.Yes:return
   files=payload([0,500,750,1000][self.render.checkedId()],self.animals.rare.value(),self.animals.diamond.value(),self.xp.value(),self.cash.value(),{k:w.value() for k,w in self.lures.items() if w.value()},self.intro.checkedId()==1,self.scopes.checkedId()==1)
   install({},'fur');install(files,'gameplay');install_success(self)
  except Exception as e:QMessageBox.warning(self,'Installation blocked',str(e))
 def remove(self):
  try:
   from installer import install
   install({},'gameplay');QMessageBox.information(self,'Gameplay','Gameplay overrides removed.')
  except Exception as e:QMessageBox.warning(self,'Installation blocked',str(e))
