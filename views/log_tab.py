import os
import re
from datetime import datetime
from typing import Dict, List, Optional

from PyQt5 import QtCore, QtGui, QtWidgets


LEVELS = {
    "ERROR": ("Lỗi", "#ff6b75"),
    "CRITICAL": ("Lỗi nghiêm trọng", "#ff6b75"),
    "WARNING": ("Cảnh báo", "#f4c56a"),
    "WARN": ("Cảnh báo", "#f4c56a"),
    "INFO": ("Thông tin", "#75d49b"),
    "DEBUG": ("Chi tiết", "#9ba6b8"),
}

LOG_PATTERN = re.compile(
    r"^(?:(?P<iso>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})\s*[-|]?\s*)?"
    r"(?:\[(?P<bracket>INFO|WARN|WARNING|ERROR|CRITICAL|DEBUG)\]|"
    r"(?P<level>INFO|WARN|WARNING|ERROR|CRITICAL|DEBUG))?\s*[-|:]?\s*"
    r"(?P<message>.*)$",
    re.IGNORECASE,
)


class LogTab(QtWidgets.QWidget):
    """Readable, filterable log viewer with safe copy/export actions."""

    def __init__(self, parent: Optional[QtWidgets.QWidget] = None) -> None:
        super().__init__(parent)
        self._rows: List[Dict[str, str]] = []
        self._source_path = ""
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        heading = QtWidgets.QHBoxLayout()
        title = QtWidgets.QLabel("Nhật ký lỗi và hoạt động")
        title.setStyleSheet("font-size: 14pt; font-weight: 700;")
        heading.addWidget(title)
        heading.addStretch(1)
        self.count_label = QtWidgets.QLabel("0 mục")
        self.count_label.setObjectName("logCount")
        heading.addWidget(self.count_label)
        layout.addLayout(heading)

        toolbar = QtWidgets.QHBoxLayout()
        toolbar.setSpacing(7)
        self.search_input = QtWidgets.QLineEdit()
        self.search_input.setPlaceholderText("Tìm trong nhật ký…")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setMinimumWidth(170)
        toolbar.addWidget(self.search_input, 1)

        self.level_filter = QtWidgets.QComboBox()
        self.level_filter.addItem("Tất cả mức", "all")
        self.level_filter.addItem("Chỉ lỗi", "error")
        self.level_filter.addItem("Cảnh báo", "warning")
        self.level_filter.addItem("Thông tin", "info")
        self.level_filter.setMinimumWidth(115)
        toolbar.addWidget(self.level_filter)

        self.auto_scroll = QtWidgets.QCheckBox("Theo dõi mới")
        self.auto_scroll.setChecked(True)
        toolbar.addWidget(self.auto_scroll)

        self.copy_btn = QtWidgets.QPushButton("Sao chép")
        self.save_btn = QtWidgets.QPushButton("Lưu ra file…")
        self.open_btn = QtWidgets.QPushButton("Mở file log")
        self.clear_btn = QtWidgets.QPushButton("Xóa")
        for button in (self.copy_btn, self.save_btn, self.open_btn, self.clear_btn):
            toolbar.addWidget(button)
        layout.addLayout(toolbar)

        self.log_table = QtWidgets.QTableWidget(0, 4)
        self.log_table.setObjectName("logTable")
        self.log_table.setHorizontalHeaderLabels(["Giờ", "Mức", "Nguồn", "Nội dung"])
        self.log_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.log_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.log_table.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.log_table.setAlternatingRowColors(True)
        self.log_table.setWordWrap(False)
        self.log_table.verticalHeader().setVisible(False)
        self.log_table.verticalHeader().setDefaultSectionSize(28)
        header = self.log_table.horizontalHeader()
        header.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QtWidgets.QHeaderView.Stretch)
        self.log_table.setStyleSheet("""
            QTableWidget#logTable { background:#171923; alternate-background-color:#1c1f2a;
                color:#e4e7ee; gridline-color:#292d39; border:1px solid #303442;
                border-radius:7px; selection-background-color:#30394d; selection-color:#fff; }
            QTableWidget#logTable::item { padding:5px 8px; color:#e4e7ee; }
            QTableWidget#logTable QHeaderView::section { background:#20232e; color:#aeb6c6;
                padding:8px; border:0; border-bottom:1px solid #343846; font-weight:600; }
        """)
        self.log_table.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.log_table.customContextMenuRequested.connect(self._show_context_menu)
        layout.addWidget(self.log_table, 1)

        self.empty_label = QtWidgets.QLabel("Chưa có nhật ký phù hợp với bộ lọc.")
        self.empty_label.setAlignment(QtCore.Qt.AlignCenter)
        self.empty_label.setStyleSheet("color:#7b8495; padding:8px;")
        layout.addWidget(self.empty_label)

        self.search_input.textChanged.connect(self._render_rows)
        self.level_filter.currentIndexChanged.connect(self._render_rows)
        self.copy_btn.clicked.connect(self.copy_selected)
        self.save_btn.clicked.connect(self.save_to_file)
        self.open_btn.clicked.connect(self.open_log_file)
        self.clear_btn.clicked.connect(self.clear)
        self.log_table.itemSelectionChanged.connect(self._sync_actions)
        self._apply_dark_table_palette()
        self._sync_actions()
        self._render_rows()

    def _apply_dark_table_palette(self) -> None:
        # QTableWidget's application-level alternating colors otherwise override
        # the dark log surface on some Windows styles.
        palette = self.log_table.palette()
        palette.setColor(QtGui.QPalette.Base, QtGui.QColor("#171923"))
        palette.setColor(QtGui.QPalette.AlternateBase, QtGui.QColor("#1c1f2a"))
        palette.setColor(QtGui.QPalette.Text, QtGui.QColor("#e4e7ee"))
        self.log_table.setPalette(palette)

    def append_log(self, message: str, level: str = "info") -> None:
        now = datetime.now()
        level_key = self._normalize_level(level)
        source, clean_message = self._extract_source(str(message))
        self._rows.append({
            "time": now.strftime("%H:%M:%S"),
            "level": level_key,
            "source": source,
            "message": clean_message,
            "raw": f"{now.strftime('%Y-%m-%d %H:%M:%S')} [{level_key}] {message}",
        })
        if len(self._rows) > 2000:
            self._rows = self._rows[-2000:]
        self._render_rows()

    def load_history(self, file_path: str, max_lines: int = 500) -> None:
        """Load the tail of a log file; file lines remain available for export."""
        try:
            path = os.fspath(file_path)
            self._source_path = path
            if not os.path.exists(path):
                self._render_rows()
                return
            with open(path, "r", encoding="utf-8", errors="replace") as handle:
                lines = handle.read().splitlines()[-max_lines:]
            for line in lines:
                self._rows.append(self._parse_line(line))
            self._rows = self._rows[-2000:]
            self._render_rows()
        except Exception:
            pass

    @staticmethod
    def _normalize_level(level: str) -> str:
        value = (level or "info").strip().upper()
        return value if value in LEVELS else "INFO"

    @staticmethod
    def _extract_source(message: str) -> tuple:
        match = re.match(r"^\[([\w .-]+)\]\s*(.*)$", message)
        if match:
            return match.group(1), match.group(2)
        return "Ứng dụng", message

    @staticmethod
    def _parse_line(line: str) -> Dict[str, str]:
        match = LOG_PATTERN.match(line.strip())
        if not match:
            return {"time": "—", "level": "INFO", "source": "Log", "message": line, "raw": line}
        level = (match.group("bracket") or match.group("level") or "INFO").upper()
        if level == "WARNING":
            level = "WARN"
        stamp = match.group("iso") or ""
        try:
            time_text = datetime.fromisoformat(stamp.replace(" ", "T")).strftime("%H:%M:%S") if stamp else "—"
        except ValueError:
            time_text = "—"
        source, message = LogTab._extract_source(match.group("message").strip())
        return {"time": time_text, "level": level, "source": source, "message": message, "raw": line}

    def _render_rows(self, *_args) -> None:
        query = self.search_input.text().strip().casefold()
        selected = self.level_filter.currentData()
        visible = []
        for row in self._rows:
            level = row["level"].upper()
            if selected == "error" and level not in ("ERROR", "CRITICAL"):
                continue
            if selected == "warning" and level not in ("WARN", "WARNING"):
                continue
            if selected == "info" and level != "INFO":
                continue
            if query and query not in " ".join((row["time"], row["level"], row["source"], row["message"])).casefold():
                continue
            visible.append(row)

        self.log_table.setUpdatesEnabled(False)
        self.log_table.setRowCount(len(visible))
        for index, row in enumerate(visible):
            self._set_cell(index, 0, row["time"], "#929bad")
            label, color = LEVELS.get(row["level"].upper(), LEVELS["INFO"])
            self._set_cell(index, 1, f"●  {label}", color)
            self._set_cell(index, 2, row["source"], "#929bad")
            self._set_cell(index, 3, row["message"], "#e4e7ee")
        self.log_table.setUpdatesEnabled(True)
        self.count_label.setText(f"{len(visible)} mục" if len(visible) == len(self._rows) else f"{len(visible)} / {len(self._rows)} mục")
        self.empty_label.setVisible(not visible)
        self.log_table.setVisible(bool(visible))
        if visible and self.auto_scroll.isChecked():
            self.log_table.scrollToBottom()
        self._sync_actions()

    def _set_cell(self, row: int, column: int, text: str, color: str) -> None:
        item = QtWidgets.QTableWidgetItem(text)
        item.setForeground(QtGui.QColor(color))
        item.setToolTip(text)
        self.log_table.setItem(row, column, item)

    def _selected_rows(self) -> List[int]:
        return sorted({index.row() for index in self.log_table.selectionModel().selectedRows()})

    def _sync_actions(self) -> None:
        has_selection = bool(self._selected_rows()) if hasattr(self, "log_table") else False
        self.copy_btn.setEnabled(has_selection)

    def copy_selected(self) -> None:
        indexes = self._selected_rows()
        if not indexes:
            return
        lines = []
        for index in indexes:
            lines.append(" | ".join(self.log_table.item(index, col).text() for col in range(4)))
        QtWidgets.QApplication.clipboard().setText("\n".join(lines))

    def save_to_file(self) -> None:
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Lưu nhật ký", "nhat_ky.log", "Log/TXT (*.log *.txt);;Tất cả file (*.*)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("Giờ | Mức | Nguồn | Nội dung\n")
                for row in self._rows:
                    handle.write(" | ".join((row["time"], row["level"], row["source"], row["message"])) + "\n")
        except OSError as exc:
            QtWidgets.QMessageBox.warning(self, "Không thể lưu nhật ký", str(exc))

    def open_log_file(self) -> None:
        if self._source_path and os.path.exists(self._source_path):
            QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(os.path.abspath(self._source_path)))
        else:
            QtWidgets.QMessageBox.information(self, "File log", "Chưa tìm thấy file facebook_scraper.log.")

    def clear(self) -> None:
        self._rows.clear()
        self._render_rows()

    def _show_context_menu(self, position) -> None:
        item = self.log_table.itemAt(position)
        if item is not None and not self.log_table.selectionModel().isRowSelected(item.row(), QtCore.QModelIndex()):
            self.log_table.selectRow(item.row())
        menu = QtWidgets.QMenu(self)
        copy_action = menu.addAction("Sao chép dòng đã chọn")
        copy_action.setEnabled(bool(self._selected_rows()))
        copy_action.triggered.connect(self.copy_selected)
        menu.exec_(self.log_table.viewport().mapToGlobal(position))
