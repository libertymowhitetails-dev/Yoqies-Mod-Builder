from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from deployable_data import originals,records,payload
class DeployablePage(QWidget):
 def __init__(self,animals):
  super().__init__(); self.animals=animals; self.edits={}; self.sliders={}; self.defaults={}
  l=QVBoxLayout(self); h=QLabel('DEPLOYABLES'); h.setObjectName('heading'); l.addWidget(h)
  note=QLabel('Experimental placement limits per reserve. Zero/unavailable entries are preserved. All six feeder types share one game limit. Maximum 200 is not engine-verified. Decoy asset limit is 200; actual in-game cap may differ.'); note.setWordWrap(True); l.addWidget(note)
  for b in originals().values():
   for k,(v,_) in records(b).items():
    if v:self.defaults.setdefault("decoys" if "decoy" in k else k,set()).add(v)
  scroll=QScrollArea(); scroll.setWidgetResizable(True); l.addWidget(scroll,1); body=QWidget(); scroll.setWidget(body); rows=QVBoxLayout(body)
  names={'decoys':'Decoys','bait_feeder_box_01_world_item':'Game feeders (shared: Box, Post, Carcass, Bear Barrel, Scent Tube, Salt Lick)','tent_world_item':'Tents','tripodstand_world_item_01':'Tripods','treestand_world_item_01':'Tree stands','groundblind_world_item':'Ground blinds','waterfowlblind_world_item':'Waterfowl blinds','layoutblind_world_item':'Layout blinds','water_layoutblind_world_item':'Water layout blinds','remote_caller_world_item_01':'Remote callers'}
  for k,vs in sorted(self.defaults.items(),key=lambda x:('decoy' in x[0],names.get(x[0],x[0]))):
   row=QHBoxLayout(); rows.addLayout(row); title=QLabel(names.get(k,k.split('_world_item')[0].replace('_',' ').title())); title.setWordWrap(True); row.addWidget(title,3); s=QSlider(Qt.Horizontal); s.setRange(1 if k=="decoys" else min(vs),200); s.setValue(max(vs)); s.setStyleSheet('QSlider::groove:horizontal {height:6px;background:#303438;} QSlider::sub-page:horizontal {background:#e5a326;} QSlider::handle:horizontal {background:#e5a326;width:15px;margin:-5px 0;border-radius:4px;}'); row.addWidget(s,3); value=QLabel(); row.addWidget(value,2); reset=QPushButton('Reset'); row.addWidget(reset); self.sliders[k]=(s,value); s.valueChanged.connect(lambda v,key=k:self.change(key,v)); reset.clicked.connect(lambda checked=False,key=k:self.reset(key)); self.reset(k)
  rows.addStretch(); bar=QHBoxLayout(); l.addLayout(bar); reset=QPushButton('Reset All'); reset.clicked.connect(self.reset_all); bar.addWidget(reset); install=QPushButton('Install Mods'); install.setObjectName('export'); install.clicked.connect(self.install); bar.addWidget(install)
 def change(self,k,v):
  self.edits[k]=v; self.sliders[k][1].setText('Selected: '+str(v))
 def reset(self,k):
  self.edits.pop(k,None); s,label=self.sliders[k]; s.blockSignals(True); s.setValue(max(self.defaults[k])); s.blockSignals(False); label.setText(('Asset limit: ' if k=='decoys' else 'Default: ')+ '/'.join(map(str,sorted(self.defaults[k]))))
 def reset_all(self):
  for k in self.sliders:self.reset(k)
 def install(self):
  try:
   from installer import install
   from install_dialog import install_success
   if QMessageBox.question(self,"Shared reserve settings","Install current deployable limits and all saved reserve population multipliers? Re-select settings from earlier sessions first.")!=QMessageBox.Yes:return
   files=payload(self.edits)
   from gameplay_data import population_patch
   for path,original in originals().items():
    rid=int(path.split("_")[-1].split(".")[0]); multiplier=self.animals.population_for(rid)
    current=files.get(path,original); changed=population_patch(current,rid,multiplier) if multiplier!=1 else current
    if changed!=original:files[path]=changed
   if not files and self.edits:
    QMessageBox.information(self,'No changed limits','Selected limits match the reference defaults. Existing overrides have not been changed. Use Reset All and Install Mods to remove them.'); return
   install(files,'deployables'); install_success(self)
  except Exception as e:QMessageBox.warning(self,'Installation blocked',str(e))
