import sys
import os
import ctypes
from pathlib import Path
from PySide6.QtWidgets import (QApplication, QMainWindow, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QWidget, QTextEdit, QFileDialog, QListWidget, QListWidgetItem, QAbstractItemView)
from PySide6.QtCore import Qt
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QIcon
from asset_pipeline import AssetPipeline

def resource_path(relative_path):
    """ Lấy đường dẫn tuyệt đối đến tài nguyên, dùng cho cả script & file .exe """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)
try:
    myappid = 'mycompany.assetpipeline.subproduct.1.2'
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except Exception:
    pass

class DragDropArea(QLabel):
    """Custom Drag & Drop Dropzone Widget."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setText("📁 DRAG & DROP MULTIPLE ZIP ARCHIVES, FOLDERS, OR ASSET FILES HERE")
        self.setStyleSheet("""
            QLabel {
                border: 2px dashed #007acc;
                border-radius: 10px;
                font-size: 13px;
                font-weight: bold;
                color: #007acc;
                background-color: #f0f8ff;
                padding: 20px;
            }
            QLabel:hover {
                border-color: #005999;
                background-color: #e6f2ff;
            }
        """)
        self.setAcceptDrops(True)
        self.main_window = parent

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls and self.main_window:
            new_paths = [url.toLocalFile() for url in urls]
            self.main_window.add_paths_to_list(new_paths)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("3D Asset Ingestion & Validation Pipeline v1.2")
        self.resize(750, 680)
        icon_path = resource_path("icon.ico")
        self.setWindowIcon(QIcon(icon_path))

        self.pipeline = AssetPipeline(max_polygons=50000, max_file_size_mb=20.0)
        self.custom_output_dir = "./processed_assets"
        self.selected_paths = []

        # Main Layout
        central_widget = QWidget()
        main_layout = QVBoxLayout(central_widget)

        #  Drag & Drop Area
        self.drop_area = DragDropArea(parent=self)
        main_layout.addWidget(self.drop_area)

        #  Selected Items Queue (List View + Action Buttons)
        queue_label = QLabel("📋 Queue List (Select items below to remove if needed):")
        queue_label.setStyleSheet("font-weight: bold; color: #ffffff; margin-top: 5px;")
        main_layout.addWidget(queue_label)

        list_layout = QHBoxLayout()
        
        # QListWidget show selected files/folders
        self.item_list_widget = QListWidget()
        self.item_list_widget.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.item_list_widget.setStyleSheet("""
            QListWidget {
                border: 1px solid #ccc;
                border-radius: 5px;
                background-color: #888888;
                font-size: 12px;
            }
            QListWidget::item:selected {
                background-color: #444444;
                color: #31708f;
            }
        """)
        list_layout.addWidget(self.item_list_widget)

        # Button cotrolling Queue
        queue_btn_layout = QVBoxLayout()
        
        self.btn_remove = QPushButton("❌ Remove Selected")
        self.btn_remove.setStyleSheet("padding: 6px 12px; background-color: #dc3545; color: white; border-radius: 4px; font-weight: bold;")
        self.btn_remove.clicked.connect(self.remove_selected_items)
        
        self.btn_clear = QPushButton("🗑️ Clear All")
        self.btn_clear.setStyleSheet("padding: 6px 12px; background-color: #6c757d; color: white; border-radius: 4px;")
        self.btn_clear.clicked.connect(self.clear_all_items)

        queue_btn_layout.addWidget(self.btn_remove)
        queue_btn_layout.addWidget(self.btn_clear)
        queue_btn_layout.addStretch()
        
        list_layout.addLayout(queue_btn_layout)
        main_layout.addLayout(list_layout)

        # Output Path Selection UI
        output_layout = QHBoxLayout()
        self.lbl_output = QLabel(f"Output Directory: {self.custom_output_dir}")
        self.lbl_output.setStyleSheet("color: #ffffff; font-size: 12px;")
        btn_browse = QPushButton("📁 Browse Destination...")
        btn_browse.clicked.connect(self.choose_output_folder)
        output_layout.addWidget(self.lbl_output)
        output_layout.addWidget(btn_browse)
        main_layout.addLayout(output_layout)

        # Action Execution Button
        self.btn_run = QPushButton("🚀 Run Automated Pipeline")
        self.btn_run.setStyleSheet("""
            QPushButton {
                font-size: 15px; 
                font-weight: bold;
                padding: 12px; 
                background-color: #28a745; 
                color: white; 
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)
        self.btn_run.clicked.connect(self.process_asset)
        main_layout.addWidget(self.btn_run)

        # Console Log & Audit Output
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setMaximumHeight(180)
        self.log_output.setPlaceholderText("Audit logs and inspection reports will be displayed here...")
        main_layout.addWidget(self.log_output)

        self.setCentralWidget(central_widget)

    def add_paths_to_list(self, new_paths):
        for path_str in new_paths:
            if path_str not in self.selected_paths:
                self.selected_paths.append(path_str)
                path_obj = Path(path_str)
                
                # Phân biệt biểu tượng File và Folder cho trực quan
                icon = "📁 [Folder]" if path_obj.is_dir() else "📄 [File]"
                item_text = f"{icon} {path_obj.name} ({path_str})"
                
                item = QListWidgetItem(item_text)
                item.setData(Qt.UserRole, path_str) # Lưu đường dẫn gốc vào item
                self.item_list_widget.addItem(item)
                
        self.log_output.append(f"📥 Added {len(new_paths)} item(s) to queue. Total: {len(self.selected_paths)}")

    def remove_selected_items(self):
        """Xóa các item được người dùng chọn (highlighted) trong List View."""
        selected_items = self.item_list_widget.selectedItems()
        if not selected_items:
            return

        for item in selected_items:
            path_str = item.data(Qt.UserRole)
            if path_str in self.selected_paths:
                self.selected_paths.remove(path_str)
            self.item_list_widget.takeItem(self.item_list_widget.row(item))
            
        self.log_output.append(f"❌ Removed {len(selected_items)} item(s). Remaining: {len(self.selected_paths)}")

    def clear_all_items(self):
        """Xóa toàn bộ danh sách queue."""
        self.selected_paths.clear()
        self.item_list_widget.clear()
        self.log_output.append("🗑️ Cleared all items from queue.")

    def choose_output_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Destination Output Directory")
        if folder:
            self.custom_output_dir = folder
            self.lbl_output.setText(f"Output Directory: {self.custom_output_dir}")

    def process_asset(self):
        if not self.selected_paths:
            self.log_output.setText("⚠️ Warning: Queue is empty! Please drag & drop items into the dropzone first.")
            return

        # Spam click disabled
        self.btn_run.setEnabled(False)
        self.btn_run.setText("⏳ Processing Pipeline...")

        total = len(self.selected_paths)
        self.log_output.setText(f"⏳ Processing batch of {total} item(s)...\n")
        QApplication.processEvents()

        processed_folders = []
        try:
            # Dùng list(...) tạo bản sao để duyệt an toàn
            for index, path in enumerate(list(self.selected_paths), start=1):
                try:
                    self.log_output.append(f"🔄 [{index}/{total}] Ingesting: {Path(path).name}...")
                    QApplication.processEvents()
                    
                    organized_folder = self.pipeline.organize_input(path, self.custom_output_dir)
                    processed_folders.append(organized_folder)
                    
                except Exception as e:
                    self.log_output.append(f"❌ ERROR processing '{Path(path).name}': {str(e)}\n")

            self.log_output.append(f"\n✅ BATCH PROCESSING COMPLETE!")
            self.log_output.append(f"📁 Target Output Path: {Path(self.custom_output_dir).resolve()}")
            self.log_output.append(f"Successfully processed {len(processed_folders)}/{total} item(s).")

            # Clear list after executed whole steps
            self.clear_all_items()

        finally:
            # Open run button again for next execute
            self.btn_run.setEnabled(True)
            self.btn_run.setText("🚀 Run Automated Pipeline")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(resource_path("icon.ico")))
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
