import sys
import os
import requests
import pandas as pd
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QFileDialog, 
                             QStackedWidget, QTableWidget, QTableWidgetItem, QMessageBox,
                             QComboBox, QHeaderView, QSplitter, QFrame, QSizePolicy, QSpacerItem)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QCursor
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

# Enable High DPI scaling
if hasattr(Qt, 'AA_EnableHighDpiScaling'):
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

API_URL = "http://localhost:8000/api/"

# --- Styling Constants ---
BG_PRIMARY = "#020617" # Very Dark Blue (Space bg)
BG_PANEL = "rgba(30, 41, 59, 0.5)" # Glassy slate
BORDER_COLOR = "rgba(255, 255, 255, 0.1)"
ACCENT_COLOR = "#3b82f6"
TEXT_PRIMARY = "#e2e8f0"
TEXT_SECONDARY = "#94a3b8"

STYLESHEET = f"""
    QMainWindow {{
        background-color: {BG_PRIMARY};
    }}
    QWidget {{
        font-family: 'Segoe UI', sans-serif;
        color: {TEXT_PRIMARY};
    }}
    QLabel {{
        background: transparent;
        border: none;
    }}
    QPushButton {{
        background-color: {ACCENT_COLOR};
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: #2563eb;
    }}
    QComboBox {{
        background-color: #1e293b;
        border: 1px solid {BORDER_COLOR};
        border-radius: 6px;
        padding: 5px;
        color: {TEXT_PRIMARY};
    }}
    QTableWidget {{
        background-color: #1e293b;
        color: {TEXT_PRIMARY};
        border: 1px solid {BORDER_COLOR};
        gridline-color: {BORDER_COLOR};
    }}
    QHeaderView::section {{
        background-color: #0f172a;
        color: {ACCENT_COLOR};
        border: none;
        padding: 5px;
    }}
"""

class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        plt.style.use('dark_background')
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.fig.patch.set_facecolor('#1e293b') # Match panel
        self.axes = self.fig.add_subplot(111)
        self.axes.set_facecolor('#1e293b')
        
        for spine in self.axes.spines.values():
            spine.set_color(TEXT_SECONDARY)
            spine.set_alpha(0.5)
        
        self.axes.tick_params(colors=TEXT_SECONDARY)
        self.axes.title.set_color(TEXT_PRIMARY)
        self.axes.yaxis.label.set_color(TEXT_SECONDARY)
        self.axes.xaxis.label.set_color(TEXT_SECONDARY)
        
        super(MplCanvas, self).__init__(self.fig)

class StatCard(QFrame):
    def __init__(self, title, value="0", parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {BG_PANEL};
                border: 1px solid {BORDER_COLOR};
                border-radius: 12px;
            }}
        """)
        layout = QVBoxLayout()
        self.val_label = QLabel(value)
        self.val_label.setStyleSheet(f"font-size: 28px; font-weight: bold; color: {ACCENT_COLOR};")
        self.val_label.setAlignment(Qt.AlignCenter)
        
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 13px; text-transform: uppercase;")
        self.title_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(self.val_label)
        layout.addWidget(self.title_label)
        self.setLayout(layout)

    def set_value(self, value):
        self.val_label.setText(str(value))

class UploadView(QWidget):
    upload_success = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Main Layout
        layout = QVBoxLayout()
        layout.setContentsMargins(50, 50, 50, 50)
        layout.setSpacing(30)
        layout.setAlignment(Qt.AlignTop)

        # 1. Header Card
        header_card = QFrame()
        header_card.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(30, 41, 59, 0.4); 
                border: 1px solid {BORDER_COLOR};
                border-radius: 15px;
            }}
        """)
        header_card.setFixedHeight(100)
        header_layout = QVBoxLayout(header_card)
        
        title = QLabel("Chemical Equipment Parameter Visualizer")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"font-size: 28px; font-weight: bold; color: #60a5fa;") 
        header_layout.addWidget(title)
        
        layout.addWidget(header_card)

        # 2. Upload Section Card
        upload_card = QFrame()
        upload_card.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(30, 41, 59, 0.4); 
                border: 1px solid {BORDER_COLOR};
                border-radius: 15px;
            }}
        """)
        upload_card.setFixedHeight(400) # Give it height as per screenshot
        
        upload_layout = QVBoxLayout(upload_card)
        upload_layout.setContentsMargins(40, 30, 40, 40)
        upload_layout.setSpacing(20)

        # "Upload CSV Dataset" Title
        lbl_subtitle = QLabel("Upload CSV Dataset")
        lbl_subtitle.setAlignment(Qt.AlignCenter)
        lbl_subtitle.setStyleSheet(f"font-size: 20px; font-weight: 600; color: white; margin-bottom: 10px;")
        upload_layout.addWidget(lbl_subtitle)

        # Dashed Area
        self.drop_area = QFrame()
        self.drop_area.setCursor(Qt.PointingHandCursor)
        self.drop_area.mousePressEvent = lambda e: self.select_file() # Make clickable
        self.drop_area.setStyleSheet(f"""
            QFrame {{
                background-color: transparent;
                border: 2px dashed {ACCENT_COLOR};
                border-radius: 12px;
            }}
            QFrame:hover {{
                background-color: rgba(59, 130, 246, 0.05);
            }}
        """)
        
        drop_layout = QVBoxLayout(self.drop_area)
        drop_layout.setAlignment(Qt.AlignCenter)
        
        self.lbl_drop = QLabel("Drag & drop your CSV file here or click to browse")
        self.lbl_drop.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 16px;")
        drop_layout.addWidget(self.lbl_drop)
        
        upload_layout.addWidget(self.drop_area)
        layout.addWidget(upload_card)

        # 3. Footer / Status Text
        self.lbl_status = QLabel("No data available..Upload a CSV to begin.")
        self.lbl_status.setAlignment(Qt.AlignCenter)
        self.lbl_status.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 14px; margin-top: 20px;")
        layout.addWidget(self.lbl_status)
        
        layout.addStretch() # Push everything up slightly
        self.setLayout(layout)
        
        self.file_path = None

    def select_file(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'Open CSV', '', "CSV Files (*.csv)")
        if fname:
            self.file_path = fname
            self.lbl_drop.setText(f"Selected: {os.path.basename(fname)}")
            self.upload_file() # Auto upload on select

    def upload_file(self):
        if not self.file_path: return
        
        self.lbl_status.setText("Uploading...")
        QApplication.processEvents()

        try:
            files = {'file': open(self.file_path, 'rb')}
            response = requests.post(f"{API_URL}upload/", files=files)
            if response.status_code == 201:
                data = response.json()
                self.upload_success.emit(data.get('id'))
            else:
                self.lbl_status.setText(f"Upload Failed: {response.text}")
        except Exception as e:
            self.lbl_status.setText(f"Connection Error: {str(e)}")

class DashboardView(QWidget):
    back_to_upload = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_bar = QHBoxLayout()
        btn_back = QPushButton("← Upload New")
        btn_back.clicked.connect(self.back_to_upload.emit)
        header_bar.addWidget(btn_back)
        header_bar.addStretch()
        
        self.combo_history = QComboBox()
        self.combo_history.setMinimumWidth(300)
        self.combo_history.currentIndexChanged.connect(self.on_combo_change)
        header_bar.addWidget(self.combo_history)
        
        layout.addLayout(header_bar)

        # Stats
        stats_layout = QHBoxLayout()
        self.card_1 = StatCard("Total Equipment")
        self.card_2 = StatCard("Avg Pressure")
        self.card_3 = StatCard("Avg Temp")
        stats_layout.addWidget(self.card_1)
        stats_layout.addWidget(self.card_2)
        stats_layout.addWidget(self.card_3)
        layout.addLayout(stats_layout)

        # Charts & Table Splitter
        splitter = QSplitter(Qt.Vertical)
        splitter.setStyleSheet(f"QSplitter::handle {{ background-color: {BORDER_COLOR}; height: 2px; }}")

        # Charts
        charts_widget = QWidget()
        charts_layout = QHBoxLayout(charts_widget)
        self.chart_dist = MplCanvas(self)
        self.chart_avg = MplCanvas(self)
        charts_layout.addWidget(self.chart_dist)
        charts_layout.addWidget(self.chart_avg)
        splitter.addWidget(charts_widget)

        # Table
        self.table = QTableWidget()
        self.table.verticalHeader().setVisible(False)
        splitter.addWidget(self.table)
        
        splitter.setSizes([400, 300]) # approximate heights
        layout.addWidget(splitter)

        self.setLayout(layout)
        self.datasets = []

    def load_dataset(self, dataset_id):
        self.refresh_history(selected_id=dataset_id)
        # Explicitly fetch data to ensure UI updates even if signal doesn't fire
        self.fetch_data(dataset_id)

    def refresh_history(self, selected_id=None):
        try:
            res = requests.get(f"{API_URL}history/")
            if res.status_code == 200:
                self.datasets = res.json()
                self.combo_history.blockSignals(True)
                self.combo_history.clear()
                
                selected_index = 0
                for i, ds in enumerate(self.datasets):
                    name = f"{ds['filename']} - {ds['uploaded_at'][:10]}"
                    self.combo_history.addItem(name, ds['id'])
                    if selected_id and ds['id'] == selected_id:
                        selected_index = i
                
                self.combo_history.setCurrentIndex(selected_index)
                self.combo_history.blockSignals(False)
        except Exception as e:
            print(f"History refresh error: {e}")

    def on_combo_change(self):
        idx = self.combo_history.currentIndex()
        if idx < 0: return
        self.fetch_data(self.combo_history.itemData(idx))

    def fetch_data(self, id):
        print(f"Fetching data for ID: {id}")
        try:
            res = requests.get(f"{API_URL}summary/{id}/")
            if res.status_code == 200:
                self.update_ui(res.json())
            else:
                print(f"API Error: {res.status_code} - {res.text}")
        except Exception as e:
            print(f"Fetch error: {e}")
            import traceback
            traceback.print_exc()

    def update_ui(self, data):
        # Handle None values safely
        total = data.get('total_count', 0)
        avg_p = data.get('avg_pressure')
        avg_t = data.get('avg_temperature')

        self.card_1.set_value(total)
        self.card_2.set_value(f"{avg_p:.2f}" if avg_p is not None else "0.00")
        self.card_3.set_value(f"{avg_t:.2f}" if avg_t is not None else "0.00")

        # Charts
        ax1 = self.chart_dist.axes
        ax1.cla()
        d = data.get('type_distribution', {})
        bars = ax1.bar(d.keys(), d.values(), color='#3b82f6', alpha=0.7)
        ax1.set_title("Distribution")
        ax1.tick_params(axis='x', rotation=45)
        # Add labels logic...
        for bar in bars:
             ax1.text(bar.get_x()+bar.get_width()/2, bar.get_height(), str(int(bar.get_height())), 
                     ha='center', va='bottom', color=TEXT_PRIMARY)

        self.chart_dist.draw()

        ax2 = self.chart_avg.axes
        ax2.cla()
        
        val_p = avg_p if avg_p is not None else 0
        val_t = avg_t if avg_t is not None else 0
        
        bars2 = ax2.bar(['Pressure', 'Temp'], [val_p, val_t], color=['#ef4444', '#10b981'], alpha=0.7)
        ax2.set_title("Averages")
        
        for bar in bars2:
             ax2.text(bar.get_x()+bar.get_width()/2, bar.get_height(), f"{bar.get_height():.1f}", 
                     ha='center', va='bottom', color=TEXT_PRIMARY)
        self.chart_avg.draw()

        # Table
        raw = data.get('raw_data', [])
        cols = ["Name", "Type", "Flowrate", "Pressure", "Temp"]
        self.table.setColumnCount(len(cols))
        self.table.setHorizontalHeaderLabels(cols)
        self.table.setRowCount(len(raw))
        for i, row in enumerate(raw):
            self.table.setItem(i, 0, QTableWidgetItem(str(row.get('name', ''))))
            self.table.setItem(i, 1, QTableWidgetItem(str(row.get('type', ''))))
            self.table.setItem(i, 2, QTableWidgetItem(str(row.get('flowrate', 0))))
            self.table.setItem(i, 3, QTableWidgetItem(str(row.get('pressure', 0))))
            self.table.setItem(i, 4, QTableWidgetItem(str(row.get('temperature', 0))))
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Chemical Equipment Parameter Visualizer")
        self.setGeometry(100, 100, 1280, 800)
        self.setStyleSheet(STYLESHEET)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.upload_view = UploadView()
        self.dashboard_view = DashboardView()

        self.stack.addWidget(self.upload_view)
        self.stack.addWidget(self.dashboard_view)

        self.upload_view.upload_success.connect(self.go_to_dashboard)
        self.dashboard_view.back_to_upload.connect(self.go_to_upload)

    def go_to_dashboard(self, id):
        self.stack.setCurrentWidget(self.dashboard_view)
        self.dashboard_view.load_dataset(id)

    def go_to_upload(self):
        self.stack.setCurrentWidget(self.upload_view)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
