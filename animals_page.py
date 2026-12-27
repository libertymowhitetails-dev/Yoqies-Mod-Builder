from PySide6.QtWidgets import *
from PySide6.QtCore import Qt,QSize
from PySide6.QtGui import QIcon,QPixmap
from scanner_art import RESERVE_IDS, reserve_art, ALIASES, ROOT
from reserves import RESERVES
from identification import THRESHOLDS
from slider_control import ValueSlider
from reserve_profiles import load_profiles,save_profiles,DEFAULT,population_for
from extended_data import PACKS, active, change
class AnimalsPage(QWidget):
 def __init__(self):
  super().__init__(); layout=QHBoxLayout(self); split=QSplitter(Qt.Horizontal);layout.addWidget(split)
  left=QWidget();l=QVBoxLayout(left);l.addWidget(QLabel('SELECT RESERVE'));self.maps=QListWidget();self.maps.setIconSize(QSize(96,60));self.maps.setWordWrap(True);l.addWidget(self.maps);split.addWidget(left)
  self.rosters={}; self.profiles=load_profiles(); self.active_reserve=None; self.loading=False;
  for name in RESERVE_IDS:
   key=next((k for k in RESERVES if name.startswith(k)),None);self.rosters[name]=RESERVES.get(key,[]);item=QListWidgetItem(QIcon(str(reserve_art(name))),name);item.setSizeHint(QSize(0,70));self.maps.addItem(item)
  center=QWidget();c=QVBoxLayout(center);self.heading=QLabel();self.heading.setObjectName('heading');c.addWidget(self.heading);self.table=QTableWidget(0,7);self.table.setHorizontalHeaderLabels(['Animal','Ø','▰ Bronze','▰ Silver','▰ Gold','◆ Diamond','Known harvests']);self.table.verticalHeader().hide();self.table.setSelectionMode(QAbstractItemView.NoSelection);self.table.setEditTriggers(QAbstractItemView.NoEditTriggers);self.table.setFocusPolicy(Qt.NoFocus);self.table.setIconSize(QSize(72,55));self.table.horizontalHeader().setSectionResizeMode(0,QHeaderView.Stretch)
  for i in range(1,7):self.table.horizontalHeader().setSectionResizeMode(i,QHeaderView.ResizeToContents)
  c.addWidget(self.table);self.note=QLabel('Reference trophy scores; — = unavailable. Bronze values may be community sourced. Reserve rosters are provisional.');self.note.setWordWrap(True);c.addWidget(self.note);split.addWidget(center)
  right=QWidget();r=QVBoxLayout(right);h=QLabel('POPULATION MODIFICATIONS');h.setObjectName('heading');r.addWidget(h);note=QLabel('Population is reserve-specific and requires regeneration. Rare fur and Diamond profiles activate globally when installed. 3x population recommended maximum.');note.setWordWrap(True);r.addWidget(note)
  self.compat_warning=QLabel('MOD COMPATIBILITY WARNING: Use either Rare Furs & Diamonds OR Extended Species. Never use both together, even on different reserves. Combining them may cause crashes or broken populations.');self.compat_warning.setWordWrap(True);self.compat_warning.setStyleSheet('color:#ff7777;font-size:11px;');r.addWidget(self.compat_warning)
  rarity_header=QLabel('RARE FURS & DIAMONDS');rarity_header.setStyleSheet('color:#e5a326;font-weight:bold;font-size:12px;');r.addWidget(rarity_header)
  for attr,label,lo,hi,val,step,suffix in [('population','Population multiplier',.1,8,1,.1,'x'),('rare','Rare fur increase',0,100,0,.5,'%'),('diamond','Diamond weight bias',0,.5,0,.005,'')]:
   r.addWidget(QLabel(label));w=ValueSlider(lo,hi,val,step,suffix);setattr(self,attr,w);r.addWidget(w)
  self.profile_status=QLabel();self.profile_status.setWordWrap(True);r.addWidget(self.profile_status)
  for w in (self.population,self.rare,self.diamond):w.slider.valueChanged.connect(self.save_current)
  reset=QPushButton('Reset this reserve');reset.clicked.connect(self.reset_profile);r.addWidget(reset)
  all_button=QPushButton('Copy settings to all reserves');all_button.clicked.connect(self.copy_all);r.addWidget(all_button)
  self.extended=QGroupBox('EXTENDED SPECIES');ex=QVBoxLayout(self.extended);self.ext_status=QLabel();ex.addWidget(self.ext_status);self.ext_list=QListWidget();self.ext_list.setMaximumHeight(120);ex.addWidget(self.ext_list);warning=QLabel('SINGLE PLAYER ONLY — Never use in multiplayer. May break the game. Requires owned reserve DLC.');warning.setWordWrap(True);warning.setStyleSheet('color:#ff7777');ex.addWidget(warning);self.ext_button=QPushButton();self.ext_button.clicked.connect(self.toggle_extended);ex.addWidget(self.ext_button);r.addWidget(self.extended)
  r.addStretch();self.apply=QPushButton('Activate Rarity Profile (Global)');self.apply.setObjectName('export');r.addWidget(self.apply);self.apply_population=QPushButton('Install Population Mods');r.addWidget(self.apply_population);scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(right);split.addWidget(scroll);split.setSizes([260,650,320]);self.maps.currentTextChanged.connect(self.show_reserve);self.maps.setCurrentRow(1)
 def update_extended(self):
  key=str(RESERVE_IDS.get(self.active_reserve,-1));self.extended.setVisible(key in PACKS and key!='core');self.compat_warning.setVisible(key in PACKS and key!='core')
  if key not in PACKS:return
  self.ext_list.clear();self.ext_list.addItems(PACKS[key]['species'])
  try:self.ext_on=key in active();self.ext_status.setText('Installed' if self.ext_on else 'Not installed');self.ext_button.setText('Remove species pack' if self.ext_on else 'Install species pack');self.ext_button.setEnabled(True)
  except Exception as e:self.ext_status.setText(str(e));self.ext_button.setEnabled(False)
 def toggle_extended(self):
  if QMessageBox.question(self,'Single player only','Close the game, disable Steam Cloud and back up your population. After installing or removing, regenerate this reserve using the Population Scanner reset. Place the original downloaded ZIPs in the extended_species folder first. Existing rarity and population/deployable overrides may need removal first. Continue?')!=QMessageBox.Yes:return
  try:
   change(RESERVE_IDS[self.active_reserve],not self.ext_on);self.show_reserve(self.active_reserve);QMessageBox.information(self,'Extended Species','Pack updated. Back up and reset this reserve population before launching the game.')
  except Exception as e:QMessageBox.warning(self,'Extended Species',str(e))
 def save_current(self,*args):
  if self.loading or self.active_reserve is None:return
  self.profiles[str(RESERVE_IDS[self.active_reserve])]=tuple(w.value() for w in (self.population,self.rare,self.diamond));save_profiles(self.profiles);self.update_indicators()
 def update_indicators(self):
  for i,name in enumerate(RESERVE_IDS):
   modified=self.profiles.get(str(RESERVE_IDS[name]),DEFAULT)!=DEFAULT
   self.maps.item(i).setToolTip('Saved custom profile (not proof of installation)' if modified else 'Default profile')
   from PySide6.QtGui import QColor
   self.maps.item(i).setForeground(QColor('#e5a326' if modified else '#e8e6e1'))
  self.profile_status.setText('Saved profile: '+str(self.active_reserve or 'None')+' — rarity installation affects all maps.')
 def reset_profile(self):
  self.loading=True
  for w,v in zip((self.population,self.rare,self.diamond),DEFAULT):w.setValue(v)
  self.loading=False;self.save_current()
 def copy_all(self):
  if QMessageBox.question(self,'Copy profiles','Replace saved settings for every reserve?')!=QMessageBox.Yes:return
  values=tuple(w.value() for w in (self.population,self.rare,self.diamond));self.profiles={str(i):values for i in RESERVE_IDS.values()};save_profiles(self.profiles);self.update_indicators()
 def population_for(self,reserve_id):return population_for(self.profiles,reserve_id)
 def show_reserve(self,name):
  if name not in RESERVE_IDS:return
  self.active_reserve=name;self.loading=True
  for w,v in zip((self.population,self.rare,self.diamond),self.profiles.get(str(RESERVE_IDS[name]),DEFAULT)):w.setValue(v)
  self.loading=False;self.update_indicators()
  self.update_extended();self.heading.setText(name); roster=sorted(self.rosters.get(name,[]));self.table.setRowCount(len(roster));self.note.setText('Reference trophy scores; — = unavailable. Bronze may be community sourced. Reserve rosters are provisional.' if roster else 'No verified roster bundled for this reserve.')
  reverse={v:k for k,v in ALIASES.items()}
  for i,key in enumerate(roster):
   label=key.replace('_',' ').title(); lookup=reverse.get(key,label);t=THRESHOLDS.get(lookup,{})
   if t.get('confidence')=='SPECULATIVE':t={}
   item=QTableWidgetItem(QIcon(str(ROOT/'wildlife_icons'/(key+'.jpg'))),label);self.table.setItem(i,0,item);self.table.setRowHeight(i,66)
   for j,(v,color) in enumerate(zip([0]+[t.get(k) for k in ('bronze','silver','gold','diamond')],['#999999','#cd8a51','#c5cbd0','#e5a326','#8fd6ff']),1):
    from PySide6.QtGui import QColor
    cell=QTableWidgetItem(['Ø','▰','▰','▰','◆'][j-1]+'  '+('—' if v is None else f'{v:g}'));cell.setTextAlignment(Qt.AlignCenter);cell.setForeground(QColor(color));self.table.setItem(i,j,cell)

  self.update_kills()
 def update_kills(self):
  from PySide6.QtGui import QColor
  tracker=getattr(self,'tracker',None)
  for i in range(self.table.rowCount()):
   name=self.table.item(i,0).text(); value='—' if not tracker or not tracker.profile else tracker.count_label(name)
   cell=QTableWidgetItem('Killed: '+value); cell.setToolTip('Minimum known harvests; full lifetime history unavailable.'); cell.setForeground(QColor('#e5a326')); self.table.setItem(i,6,cell)
