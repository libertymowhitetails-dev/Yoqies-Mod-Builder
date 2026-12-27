import json,re,csv
from pathlib import Path
from PySide6.QtWidgets import *
from PySide6.QtCore import QTimer, Qt, QSize
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QLinearGradient, QFont
from population_monitor import Monitor
from detection import detect, remember, valid_game, population_files, settings
from reserves import RESERVES
from identification import SPECIES, RESERVE, classify, great_one_count
import mod_fur_prediction as fur_mode
from scanner_summary import summarize, fur_breakdown
from identification import load
GO_RESERVES=load("great_one_species")["reserves"]
from scanner_art import animal_art, reserve_art, display_species
ROOT=Path(__file__).parent
class ReserveBanner(QWidget):
    def __init__(self):
        super().__init__(); self.art=QPixmap(); self.name='Select a reserve'; self.setFixedHeight(48)
    def set_reserve(self,name,path=None):
        self.name=name; self.art=QPixmap(str(path)) if path else QPixmap(); self.update()
    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.SmoothPixmapTransform); p.fillRect(self.rect(),QColor('#202326'))
        if not self.art.isNull():
            art=self.art.scaled(self.size(),Qt.KeepAspectRatioByExpanding,Qt.SmoothTransformation); p.drawPixmap((self.width()-art.width())//2,(self.height()-art.height())//2,art)
        g=QLinearGradient(0,0,self.width(),0); g.setColorAt(0,QColor(8,10,11,245)); g.setColorAt(0.65,QColor(8,10,11,110)); g.setColorAt(1,QColor(8,10,11,35)); p.fillRect(self.rect(),g)
        p.setPen(QColor('#e5a326')); p.setFont(QFont('Segoe UI',9,QFont.Bold)); p.drawText(12,14,'RESERVE OVERVIEW'); p.setPen(QColor('#f4f0e8')); p.setFont(QFont('Segoe UI',19,QFont.Bold)); p.drawText(12,38,self.name)

class PopulationPage(QWidget):
    def __init__(self):
        super().__init__()
        self.folder,self.game,self.candidates=detect(); self.rows=[]; self.baseline={}; self.signature=None; self.monitor=Monitor(); self.selected_key=None
        try: self.names=json.loads(settings().get('reserve_labels','{}'))
        except (ValueError,TypeError): self.names={}
        self.names={**self.names,**RESERVE}
        try: self.species_names=json.loads(settings().get('species_labels','{}'))
        except (ValueError,TypeError): self.species_names={}
        self.species_names={**self.species_names,**SPECIES}
        self.catalog_names=sorted(a['name'] for a in json.loads((ROOT/'catalog.json').read_text(encoding='utf-8'))['animals'])
        self.setObjectName('populationDashboard')
        self.setStyleSheet("""
        QWidget#populationDashboard {background:#0b0d0e;}
        QWidget#reservePanel, QWidget#dashboardPanel {background:#101214;border-radius:10px;}
        QLabel {background:transparent;}
        QFrame#metric {background:#191c1f;border:1px solid #34383b;border-radius:9px;}
        QLabel#metricLabel {color:#b9bdc1;font-size:12px;font-weight:600;}
        QLabel#metricValue {color:#e5a326;font-size:24px;font-weight:700;}
        QListWidget {background:#101214;border:0;outline:0;}
        QListWidget::item {padding:5px;border-bottom:1px solid #24272a;}
        QListWidget::item:selected {background:#3b2d18;color:#ffd58a;border:1px solid #a8782b;border-radius:6px;}
        QTabWidget::pane {border:1px solid #303438;border-radius:7px;background:#141719;}
        QTabBar::tab {background:#202326;color:#c9cbd0;padding:8px 24px;margin-right:4px;border-top-left-radius:6px;border-top-right-radius:6px;font-weight:600;}
        QTabBar::tab:selected {background:#e5a326;color:#101214;}
        QTableWidget::item:selected {background:#49371e;color:#ffe0a0;}
        QTableWidget {background:#141719;alternate-background-color:#1b1e20;border:0;gridline-color:#282b2e;font-size:13px;}
        QHeaderView::section {background:#25282b;color:#e5b65e;padding:8px;border:0;font-weight:600;}
        QPushButton {padding:6px 12px;}
        """)
        layout=QVBoxLayout(self); layout.setContentsMargins(8,4,8,4); layout.setSpacing(5)
        title=QLabel('POPULATION SCANNER'); title.setObjectName('heading'); layout.addWidget(title)
        self.status=QLabel(); layout.addWidget(self.status)
        split=QSplitter(); layout.addWidget(split,1)
        left=QWidget(); left.setObjectName("reservePanel"); left.setMaximumWidth(340); left.setMinimumWidth(270); lv=QVBoxLayout(left); lv.setContentsMargins(8,8,8,8); lv.addWidget(QLabel('SELECT RESERVE')); self.button(lv,'Refresh All',self.refresh_all); lv.addWidget(QLabel('Automatic monitoring · 5 sec'));  self.reserves=QListWidget(); self.reserves.setIconSize(QSize(78,48)); self.reserves.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff); self.reserves.setWordWrap(True); lv.addWidget(self.reserves,1); split.addWidget(left)
        self.button(lv,'Assign reserve name…',self.assign)
        right=QWidget(); right.setObjectName("dashboardPanel"); rv=QVBoxLayout(right); rv.setContentsMargins(8,6,8,6); rv.setSpacing(6); split.addWidget(right); split.setSizes([310,1000]); split.setStretchFactor(0,0); split.setStretchFactor(1,1)
        self.banner=ReserveBanner(); head=QHBoxLayout(); rv.addLayout(head); head.addWidget(self.banner,1)
        self.comparison=QLabel(); self.comparison.setWordWrap(True); rv.addWidget(self.comparison)
        self.result=QLabel(); self.result.setWordWrap(True); self.result.setStyleSheet('color:#aeb3b8;font-size:11px;'); rv.addWidget(self.result)
        cards=QGridLayout(); cards.setSpacing(7); rv.addLayout(cards)
        self.values=[]
        for i,name in enumerate(['Total animals','Diamonds (score)','Rare furs (estimated)','Very rare furs (estimated)']):
            card=QFrame(); card.setObjectName('metric'); cl=QVBoxLayout(card); cl.setContentsMargins(12,5,12,5); cl.setSpacing(0); label=QLabel(name.upper()); label.setObjectName('metricLabel'); cl.addWidget(label); value=QLabel('—'); value.setObjectName('metricValue'); cl.addWidget(value); self.values.append(value); cards.addWidget(card,0,i); value.setStyleSheet("color:#8dd9ee;" if i==1 else "color:#a5b9f5;" if i==2 else "color:#e5a326;")
        bar=QHBoxLayout(); rv.addLayout(bar); self.button(bar,'Scan population',self.scan).setObjectName('export')
        self.search=QLineEdit(); self.search.setPlaceholderText('Search species or group…'); bar.addWidget(self.search)
        self.tabs=QTabWidget(); rv.addWidget(self.tabs,1)
        overview=QWidget(); ov=QVBoxLayout(overview); self.overview=QLabel(); self.overview.setWordWrap(True); ov.addWidget(self.overview); ov.addStretch(); self.overview.hide(); overview.setParent(self); overview.hide()
        species=QWidget(); sv=QVBoxLayout(species); sv.setContentsMargins(0,0,0,0)
        self.group_table=QTableWidget(0,7); self.group_table.setHorizontalHeaderLabels(['Species','Total','GO','Diamond','Gold','Rare','Very rare']); self.group_table.horizontalHeader().setSectionResizeMode(0,QHeaderView.Stretch)
        for col in range(1,7):
            self.group_table.horizontalHeader().setSectionResizeMode(col,QHeaderView.Fixed); self.group_table.setColumnWidth(col, 145 if col in (5,6) else 70)
        self.group_table.setEditTriggers(QAbstractItemView.NoEditTriggers); self.group_table.setSelectionBehavior(QAbstractItemView.SelectRows); self.group_table.verticalHeader().hide(); self.group_table.setIconSize(QSize(76,44)); self.group_table.setAlternatingRowColors(True); self.group_table.setShowGrid(False); sv.addWidget(self.group_table,1)
        self.rare_table=QTableWidget(0,4); self.rare_table.setHorizontalHeaderLabels(['Species','Fur variation','Rarity','Count']); self.rare_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.rare_table.verticalHeader().hide(); self.rare_table.setEditTriggers(QAbstractItemView.NoEditTriggers); self.rare_table.setAlternatingRowColors(True); self.rare_table.setShowGrid(False)

        self.tabs.addTab(species,'Species'); self.tabs.addTab(self.rare_table,'Rare discoveries')
        animals=QWidget(); avv=QVBoxLayout(animals); self.animal_group=QComboBox(); avv.addWidget(self.animal_group); self.animal_table=QTableWidget(0,3); self.animal_table.setHorizontalHeaderLabels(['Animal','Saved trophy score','Fur / medal']); self.animal_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.animal_table.setEditTriggers(QAbstractItemView.NoEditTriggers); self.animal_table.verticalHeader().hide(); self.animal_table.setAlternatingRowColors(True); self.animal_table.setShowGrid(False); avv.addWidget(self.animal_table,1); self.animal_dialog=QDialog(self); self.animal_dialog.setWindowTitle('Individual animals'); self.animal_dialog.resize(850,550); QVBoxLayout(self.animal_dialog).addWidget(animals)
        self.compare=QLabel(); self.compare.setWordWrap(True); rv.addWidget(self.compare)
        menu=QMenu(self); settings_button=QPushButton('Settings ▾'); settings_button.setMenu(menu); self.settings_button=settings_button
        for label,fn in [('Assign verified species name…',self.assign_species),('Export records (CSV)',self.export_records),('Set before-reset baseline',self.capture),('Compare with baseline',self.scan),('Restore population',self.restore_population)]: menu.addAction(label,fn)
        self.button(bar,'Reset Reserve',self.wipe_population).setStyleSheet('color:#e66b6b;border:1px solid #a54c4c;')
        self.tabs.setCurrentIndex(0); self.search.textChanged.connect(self.filter_groups); self.animal_group.currentIndexChanged.connect(self.show_animals); self.group_table.cellDoubleClicked.connect(self.open_group)
        self.advanced=QGroupBox('Advanced diagnostics / folder settings'); self.advanced.setCheckable(True); self.advanced.setChecked(False); layout.addWidget(self.advanced)
        av=QVBoxLayout(self.advanced); self.details=QWidget(); av.addWidget(self.details); dv=QVBoxLayout(self.details); self.details.hide(); self.advanced.toggled.connect(self.details.setVisible)
        self.paths=QLabel(); self.paths.setWordWrap(True); dv.addWidget(self.paths); dv.addWidget(self.settings_button)
        b=QHBoxLayout(); dv.addLayout(b)
        for name,fn in [('Choose save folder',self.choose),('Auto detect',self.redetect),('Save snapshot',self.save),('Load baseline',self.load)]: self.button(b,name,fn)
        self.tech=QLabel(); self.tech.setWordWrap(True); dv.addWidget(self.tech)
        self.reserves.currentItemChanged.connect(self.show_selected)
        self.update_paths(); self.scan(); self.timer=QTimer(self); self.timer.timeout.connect(self.poll); self.timer.start(5000); self.pending_wipe=None; self.queue_timer=QTimer(self); self.queue_timer.timeout.connect(self.check_queued_wipe); self.queue_timer.start(3000)
    def button(self,layout,name,fn):
        b=QPushButton(name); b.clicked.connect(lambda checked=False:fn()); layout.addWidget(b); return b
    def choose(self):
        p=QFileDialog.getExistingDirectory(self,'Choose population folder')
        if p:
            if not population_files(p): QMessageBox.warning(self,'Invalid folder','No active population files found.'); return
            self.folder=Path(p); self.baseline={}; self.persist('save',p); self.update_paths(); self.scan()
    def persist(self,key,p):
        try: remember(key,p)
        except OSError as e: QMessageBox.warning(self,'Settings not saved',str(e))
    def choose_game(self):
        p=QFileDialog.getExistingDirectory(self,'Choose game installation')
        if p:
            if not valid_game(p): QMessageBox.warning(self,'Invalid folder','Game executable not found.'); return
            self.game=Path(p); self.persist('game',p); self.update_paths()
    def redetect(self):
        old=self.folder; self.folder,self.game,self.candidates=detect()
        if old!=self.folder: self.baseline={}
        self.update_paths(); self.scan()
    def update_paths(self):
        mod=self.game/'dropzone'/'global'/'global_animal_types.blo' if self.game else None
        self.paths.setText(f'Game: {self.game or "Not detected"}\nSaves: {self.folder or "Choose active save folder"}\nBLO override: {"Present" if mod and mod.is_file() else "Not found"} (presence does not prove loading)')
    def refresh_all(self):
        if not self.folder:
            self.redetect()
        else:
            self.scan()
    def poll(self):
        if not self.folder:
            folder,game,candidates=detect()
            if not folder:return
            self.folder,self.game,self.candidates=folder,game,candidates
        self.scan(force=False)
    def scan(self,force=True):
        current=self.reserves.currentItem(); selected=self.selected_key or (current.data(Qt.UserRole) if current else None)
        try:
            if not self.game or not valid_game(self.game):
                _,self.game,_=detect()
            changed=fur_mode.configure(self.game, force=force)
            rows=self.monitor.read(self.folder,force or changed)
            if rows is None:return
            self.rows=rows; duplicates=[]
            if self.folder:
                duplicates=[p.name for p in self.folder.iterdir() if p.is_file() and re.fullmatch(r'animal_population_\d+ \(\d+\)',p.name)]
        except OSError as e: self.status.setText(str(e)); return
        self.status.setText(f'{len(self.rows)} active files • {sum("sha256" in r for r in self.rows)} decoded • {len(duplicates)} duplicate copies ignored' if self.folder else 'Save folder not detected. Open Advanced diagnostics to select it.')
        self.update_paths(); self.paths.setText(self.paths.text()+('\nIgnored copies: '+', '.join(sorted(duplicates)) if duplicates else ''))
        self.reserves.blockSignals(True); self.reserves.clear(); index=0
        for i,r in enumerate(self.rows):
            key=r['file'];
            if key in ('animal_population_5','animal_population_7','animal_population_15') and key not in self.names: continue
            name=self.names.get(key); item=QListWidgetItem(name or 'Unmapped slot '+key.rsplit('_',1)[1]); item.setData(Qt.UserRole,key); item.setToolTip(key+(' — reference or assigned name' if name else ' — map name not verified'))
            art=reserve_art(name); item.setSizeHint(QSize(0,58))
            if art.exists(): item.setIcon(QIcon(str(art)))
            else: item.setIcon(self.style().standardIcon(QStyle.SP_DirIcon))
            self.reserves.addItem(item)
            if key==selected:index=self.reserves.count()-1
        if self.reserves.count():self.reserves.setCurrentRow(index)
        self.reserves.blockSignals(False)
        self.show_selected()
        # show_selected records the actual current selection
    def show_selected(self,*args):
        item=self.reserves.currentItem(); r=next((r for r in self.rows if item and r['file']==item.data(Qt.UserRole)),None)
        if not r:
            self.banner.set_reserve('Select a reserve'); self.current_groups=[]; self.animal_group.clear(); self.animal_table.setRowCount(0); self.overview.clear(); self.result.clear(); self.comparison.clear(); self.compare.clear(); self.tech.clear(); self.group_table.setRowCount(0); self.rare_table.setRowCount(0)
            for v in self.values:v.setText('—')
            return
        self.selected_key=item.data(Qt.UserRole)
        self.banner.set_reserve(item.text())
        h=r.get('sha256'); old=self.baseline.get(r['file']); self.result.setText('Population file decoded successfully.' if h else 'Cannot decode: '+r.get('error','Unknown error'))
        self.comparison.clear()
        groups=r.get('groups'); self.group_table.setRowCount(0); self.rare_table.setRowCount(0); self.animal_group.clear(); self.animal_table.setRowCount(0); self.current_groups=groups or []
        for v in self.values:v.setText('—')
        if groups is not None:
            self.values[0].setText(f"{sum(len(g['animals']) for g in groups):,}")
            self.result.setText(fur_mode.status+' • medals are saved-score estimates • + indicates unresolved records.' if groups else 'No animal records in this file.')
            eligible=set(GO_RESERVES.get(r['file'].rsplit('_',1)[-1],[]))
            groups=sorted(groups,key=lambda g:(self.species_names.get(g['species']) not in eligible, self.species_names.get(g['species'],'').casefold()))
            self.current_groups=groups
            for i,g in enumerate(groups):
                name=self.group_name(g,i); self.group_table.insertRow(i); self.group_table.setRowHeight(i,50)
                cell=QTableWidgetItem(name); cell.setData(Qt.UserRole,g['species']); cell.setToolTip('Internal identifier: '+g['species']); key=self.species_names.get(g['species'],''); art=animal_art(key)
                if key and art.exists():cell.setIcon(QIcon(str(art)))
                self.group_table.setItem(i,0,cell); self.animal_group.addItem(name,i)
                medals,rarity,finds=summarize(self.species_names.get(g['species']),g['animals'])
                go,go_unknown=great_one_count(key,g['animals'])
                for col,val in enumerate([len(g['animals']),go,medals['Diamond'],medals['Gold']],1):
                    unknown=medals['Unknown'] if col in (3,4) else 0
                    text=(('?' if not go else f'{go:,}+') if go_unknown else f'{go:,}') if col==2 else f'{val:,}'+('+' if unknown else '')
                    c=QTableWidgetItem(text); c.setTextAlignment(Qt.AlignCenter)
                    if col==2: c.setToolTip(f'{go} Great One flag matches; {go_unknown} unresolved records. Flag validated against a Moose harvest; other species not yet independently verified.')
                    if col in (2,3,4): c.setForeground(QColor({2:'#e5a326',3:'#8dd9ee',4:'#e5a326'}[col]))
                    self.group_table.setItem(i,col,c)
                for col,bands in [(5,('rare',)),(6,('very_rare','super_rare'))]:
                    text,tip=fur_breakdown(key,g['animals'],bands)
                    c=QTableWidgetItem(text+(' +' if rarity[None] or rarity['rare_unspecified'] or any(classify(key,a)[0] is None for a in g['animals']) else '')); c.setToolTip(tip+'\n◆ = predicted Diamond score'); c.setForeground(QColor('#a5b9f5' if col==5 else '#e5a326')); self.group_table.setItem(i,col,c)
                for (fur,rar),count in sorted(finds.items()):
                    j=self.rare_table.rowCount(); self.rare_table.insertRow(j)
                    for col,val in enumerate([name,fur,rar.replace('_',' ').title(),f'{count:,}']): self.rare_table.setItem(j,col,QTableWidgetItem(val))
            pred=[classify(self.species_names.get(g['species']),a) for g in groups for a in g['animals']]
            from waypoint_furs import describe as vanilla
            bands=('rare','very_rare','super_rare','rare_unspecified')
            original=sum(vanilla(self.species_names.get(g['species']),a['seed'],a['gender'])[1] in bands for g in groups for a in g['animals'])
            current=sum(r in bands for f,r,m in pred); unknown=sum(r is None for f,r,m in pred)
            self.comparison.setText(f'Combined predicted rares: original {original:,} → current {current:,} ({current-original:+,}) | Unknown rarity: {unknown:,} | Same saved animals')
            self.values[1].setText(f"{sum(m=='Diamond' for f,r,m in pred):,}"+('+' if any(m=='Unknown' for f,r,m in pred) else ''))
            self.values[2].setText(f"{sum(r=='rare' for f,r,m in pred):,}"+('+' if any(r in (None,'rare_unspecified') for f,r,m in pred) else ''))
            self.values[3].setText(f"{sum(r in ('very_rare','super_rare') for f,r,m in pred):,}"+('+' if any(r in (None,'rare_unspecified') for f,r,m in pred) else ''))
            self.result.setText(self.result.text()+f' • {sum(f is None for f,r,m in pred):,} exact furs unresolved • {sum(r=="rare_unspecified" for f,r,m in pred):,} rare/very rare (tier unresolved)')
            self.group_table.resizeRowsToContents()
            for row in range(self.group_table.rowCount()): self.group_table.setRowHeight(row,max(50,self.group_table.rowHeight(row)))
            self.filter_groups(); self.show_animals()
            self.overview.setText('Saved animal records are available in the Species and Animals tabs. Furs are predictions using matched installed weights when available. Medals are score predictions; Great One counts use the saved feature flag; ? means unavailable and + means incomplete. Exact Fabled variants are not resolved. Reserve and species names may be assigned manually; unknown groups are not guessed.')
        elif h:self.result.setText('File decompressed; record decoding failed: '+r.get('record_error','Unknown error'))
        self.compare.setText('No baseline. Set one before resetting your reserve.' if not self.baseline else 'No matching baseline for this reserve.' if old is None else 'Comparison unavailable: decoding failed.' if not h else 'Population payload unchanged.' if h==old else 'Population payload changed. This alone does not prove a reset.')
        self.tech.setText(f"Saved at: {__import__('datetime').datetime.fromtimestamp(r['modified']).isoformat(sep=' ',timespec='seconds') if 'modified' in r else 'unknown'} | File: {r['file']} | File bytes: {r.get('bytes','—')} | Decoded bytes: {r.get('decoded','—')}\nFingerprint: {h or '—'}")
    def group_name(self,g,i):
        key=self.species_names.get(g['species']); return display_species(key).replace('_',' ') if key else f'Unidentified species {i+1}'
    def filter_groups(self,*args):
        q=self.search.text().casefold()
        for i in range(self.group_table.rowCount()):self.group_table.setRowHidden(i,q not in self.group_table.item(i,0).text().casefold())
    def show_animals(self,*args):
        self.animal_table.setRowCount(0); i=self.animal_group.currentData(); groups=getattr(self,'current_groups',[])
        if i is None or i>=len(groups):return
        animals=groups[i]['animals']; self.animal_table.setRowCount(len(animals))
        for j,a in enumerate(animals):
            for k,v in enumerate([f'{j+1:,}',f"{a['score']:,.2f}",' / '.join([classify(self.species_names.get(groups[i]['species']),a)[0] or 'Unknown fur',classify(self.species_names.get(groups[i]['species']),a)[2]])]):self.animal_table.setItem(j,k,QTableWidgetItem(v))
    def open_group(self,row,col):
        self.animal_group.setCurrentIndex(row); self.animal_dialog.show()
    def assign_species(self):
        row=self.group_table.currentRow()
        if row<0:return
        key=self.group_table.item(row,0).data(Qt.UserRole); options=['Unassigned',*self.catalog_names]; name,ok=QInputDialog.getItem(self,'Assign species','Select only a verified species identity:',options,0,False)
        if ok:
            if name=='Unassigned':self.species_names.pop(key,None)
            else:self.species_names[key]=name
            self.persist('species_labels',json.dumps(self.species_names)); self.show_selected()
    def export_records(self):
        item=self.reserves.currentItem(); r=next((r for r in self.rows if item and r["file"]==item.data(Qt.UserRole)),None)
        if not r or "groups" not in r:return
        p,_=QFileDialog.getSaveFileName(self,"Export animal records",r["file"]+".csv","CSV (*.csv)")
        if p:
            try:
                with open(p,"w",newline="",encoding="utf-8") as f:
                    w=csv.writer(f); w.writerow(["species_hash","gender_code","saved_score","fur_seed","feature_flags"])
                    for g in r["groups"]:
                        for a in g["animals"]:w.writerow([g["species"],a["gender"],a["score"],a["seed"],a["flags"]])
            except OSError as e: QMessageBox.warning(self,"Export failed",str(e))
    def assign(self):
        item=self.reserves.currentItem()
        if not item:return
        key=item.data(Qt.UserRole); options=['Unassigned',*RESERVES]; name,ok=QInputDialog.getItem(self,'Assign reserve name','Choose only if you know which map this file belongs to:',options,options.index(self.names[key]) if self.names.get(key) in options else 0,False)
        if ok:
            if name=='Unassigned':self.names.pop(key,None)
            else:self.names[key]=name
            self.persist('reserve_labels',json.dumps(self.names)); self.scan()
    def capture(self):
        self.scan(); self.baseline={r['file']:r['sha256'] for r in self.rows if 'sha256' in r}; self.show_selected()
    def save(self):
        if not self.rows:return
        p,_=QFileDialog.getSaveFileName(self,'Save snapshot','population_snapshot.json','JSON (*.json)')
        if p:
            try: Path(p).write_text(json.dumps([{k:v for k,v in r.items() if k!="groups"} for r in self.rows],indent=2),encoding='utf-8')
            except Exception as e: QMessageBox.warning(self,'Snapshot failed',str(e))
    def load(self):
        p,_=QFileDialog.getOpenFileName(self,'Load baseline','','JSON (*.json)')
        if p:
            try:self.baseline={r['file']:r['sha256'] for r in json.loads(Path(p).read_text(encoding='utf-8')) if 'sha256' in r}; self.scan()
            except Exception as e: QMessageBox.warning(self,'Invalid snapshot',str(e))

    def reset_mode(self):
        from PySide6.QtWidgets import QInputDialog
        mode,ok=QInputDialog.getItem(self,'Reset Reserve','Choose reset type:', ['Full Reserve Reset (population + need zones)','Population Only'],0,False)
        if not ok:return False
        if mode.startswith('Full'):
            QMessageBox.warning(self,'Full reset unavailable','Need-zone files contain multiple reserves. Selective record removal is not yet verified. No files were changed. Population Only remains available.')
            return False
        return True

    def wipe_population(self):
        from population_reset import wipe,targets
        item=self.reserves.currentItem()
        if not item or not self.folder:return
        if not self.reset_mode():return
        key=item.data(Qt.UserRole)
        try: files=targets(self.folder,key)
        except Exception as e: QMessageBox.warning(self,'Wipe unavailable',str(e)); return
        if QMessageBox.question(self,'Wipe population',f'Close the game and disable Steam Cloud temporarily. Back up and remove {len(files)} population file(s) for {item.text()}? All existing animals may be lost. Regeneration is not yet verified.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        try:
            self.capture(); backup=wipe(self.folder,key); self.scan(); QMessageBox.information(self,'Population quarantined',f'Backup: {backup}\nLaunch the game to test regeneration. Restore is available in Advanced diagnostics.')
        except Exception as e: QMessageBox.warning(self,'Wipe failed',str(e))
    def restore_population(self):
        from population_reset import restore
        from detection import CONFIG
        if not self.folder:return
        p,_=QFileDialog.getOpenFileName(self,'Select backup manifest',str(CONFIG.parent/'PopulationBackups'),'Manifest (manifest.json)')
        if not p:return
        if QMessageBox.question(self,'Restore population','Restore missing population files from this backup?',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        try: restore(self.folder,p); self.scan(); QMessageBox.information(self,'Restore','Population files restored.')
        except Exception as e: QMessageBox.warning(self,'Restore failed',str(e))

    def queue_wipe(self):
        item=self.reserves.currentItem()
        if not item or not self.folder: return
        if not self.reset_mode():return
        if QMessageBox.question(self,'Queue wipe','Request a population wipe for '+item.text()+' after the game closes? You must confirm again before files are removed.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        self.pending_wipe=(self.folder,item.data(Qt.UserRole),item.text())
    def check_queued_wipe(self):
        from population_reset import game_closed,wipe
        if not self.pending_wipe:return
        try:
            if not game_closed():return
        except Exception:return
        folder,key,name=self.pending_wipe; self.pending_wipe=None
        if QMessageBox.question(self,'Confirm queued wipe','Game closed. Back up and remove population for '+name+'? Disable Steam Cloud and back up your entire save first.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        try:
            backup=wipe(folder,key); self.scan(); QMessageBox.information(self,'Population quarantined',str(backup))
        except Exception as e: QMessageBox.warning(self,'Wipe failed',str(e))
