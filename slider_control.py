from PySide6.QtWidgets import QWidget,QHBoxLayout,QSlider,QLabel
from PySide6.QtCore import Qt
class ValueSlider(QWidget):
 def __init__(self,lo,hi,value,step=1,suffix='',default_zero=False):
  super().__init__(); self.step=step; self.suffix=suffix; self.default_zero=default_zero
  l=QHBoxLayout(self);l.setContentsMargins(0,0,0,0);self.slider=QSlider(Qt.Horizontal);self.slider.setRange(round(lo/step),round(hi/step));self.slider.setStyleSheet('QSlider::groove:horizontal {height:6px;background:#303438;} QSlider::sub-page:horizontal {background:#e5a326;} QSlider::handle:horizontal {background:#e5a326;width:15px;margin:-5px 0;border-radius:4px;}');l.addWidget(self.slider,1);self.label=QLabel();self.label.setMinimumWidth(70);l.addWidget(self.label);self.slider.valueChanged.connect(self.refresh);self.setValue(value);self.refresh()
 def value(self):return round(self.slider.value()*self.step,6)
 def setValue(self,v):self.slider.setValue(round(v/self.step))
 def refresh(self,*args):self.label.setText('Default' if self.default_zero and not self.value() else f'{self.value():g}{self.suffix}')
