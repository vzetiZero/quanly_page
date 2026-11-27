from typing import Any, Dict, List, Optional

from PyQt5 import QtCore, QtGui, QtWidgets

# ── Thứ tự cột bảng page (Chọn lên đầu) ───────────────────────────
PAGE_COL_SELECT = 0
PAGE_COL_INDEX = 1
PAGE_COL_NAME = 2
PAGE_COL_TOKEN_STATUS = 3
PAGE_COL_POST_STATUS = 4
PAGE_COL_ACCOUNT = 5
PAGE_COL_ID = 6
PAGE_COL_OPEN = 7
PAGE_COL_ACCESS_TOKEN = 8
PAGE_COL_FOLLOWERS = 9
PAGE_COL_VIEWS = 10

PAGE_HEADERS = [
    "Chọn", "STT", "Tên Page", "Trạng thái token", "Trạng thái đăng",
    "Tài khoản", "Page ID", "Open trang", "Page Access Token",
    "Followers", "View video",
]


def chunked_batches(items: List[Any], size: int) -> List[List[Any]]:
    if size <= 1:
        return [list(items)]
    return [list(items[index : index + size]) for index in range(0, len(items), size)]


class SelectablePageTable(QtWidgets.QTableWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._drag_selecting = False
        self._drag_last_row: Optional[int] = None
        self._drag_base_state: Optional[bool] = None
        self._drag_moved = False
        self.window_ref: Any = None

    def mousePressEvent(self, event: QtGui.QMouseEvent) -> None:
        if event.button() == QtCore.Qt.LeftButton:
            row = self.rowAt(event.pos().y())
            col = self.columnAt(event.pos().x())
            if row >= 0 and col == PAGE_COL_SELECT:
                self._drag_selecting = True
                self._drag_last_row = row
                self._drag_base_state = self._is_row_selected(row)
                self._drag_moved = False
                self.setFocus()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QtGui.QMouseEvent) -> None:
        if self._drag_selecting:
            row = self.rowAt(event.pos().y())
            col = self.columnAt(event.pos().x())
            if row >= 0 and col == PAGE_COL_SELECT and row != self._drag_last_row:
                self._apply_toggle_drag_selection(row)
                self._drag_moved = True
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QtGui.QMouseEvent) -> None:
        if event.button() == QtCore.Qt.LeftButton and self._drag_selecting:
            if not self._drag_moved and self._drag_last_row is not None:
                self._toggle_row_selection(self._drag_last_row)
            self._drag_selecting = False
            self._drag_last_row = None
            self._drag_base_state = None
            self._drag_moved = False
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _is_row_selected(self, row: int) -> bool:
        item = self.item(row, PAGE_COL_SELECT)
        return item is not None and item.checkState() == QtCore.Qt.Checked

    def _set_row_selection(self, row: int, checked: bool) -> None:
        if row < 0 or row >= self.rowCount():
            return
        item = self.item(row, PAGE_COL_SELECT)
        if item is None:
            return
        self.blockSignals(True)
        item.setCheckState(QtCore.Qt.Checked if checked else QtCore.Qt.Unchecked)
        self.blockSignals(False)
        ref = self.window_ref
        if ref is None:
            return
        key = item.data(QtCore.Qt.UserRole)
        if key is None:
            id_item = self.item(row, PAGE_COL_ID)
            key = id_item.text() if id_item is not None else ""
        if hasattr(ref, "page_selection_states"):
            ref.page_selection_states[key] = checked
        if hasattr(ref, "_update_page_selection_summary"):
            ref._update_page_selection_summary()

    def _toggle_row_selection(self, row: int) -> None:
        if row < 0 or row >= self.rowCount():
            return
        self._set_row_selection(row, not self._is_row_selected(row))

    def _on_page_table_cell_clicked(self, row: int, col: int) -> None:
        if col != PAGE_COL_SELECT:
            return
        self._toggle_row_selection(row)

    def _apply_toggle_drag_selection(self, row: int) -> None:
        if self._drag_last_row is None or self._drag_base_state is None:
            return
        start_row = min(self._drag_last_row, row)
        end_row = max(self._drag_last_row, row)
        for target_row in range(start_row, end_row + 1):
            self._set_row_selection(target_row, not self._drag_base_state)
        self._drag_last_row = row


def apply_small_button_style(button: QtWidgets.QPushButton) -> None:
    button.setStyleSheet(
        """
        QPushButton:!primary {
            background: #f3f7fc; color: #1b1b1b; border: 1px solid #d7dce3;
            border-radius: 6px; padding: 5px 11px; min-height: 26px; min-width: 58px;
            font-weight: 600;
        }
        QPushButton:hover { background: #e9f2ff; border-color: #91baff; }
        QPushButton:pressed { background: #d8e8ff; }
        QPushButton:disabled { background: #f3f3f3; border-color: #e5e5e5; color: #999999; }
        """
    )


def build_overlay(parent: QtWidgets.QWidget) -> tuple:
    overlay = QtWidgets.QWidget(parent)
    overlay.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, False)
    overlay.setStyleSheet("background: rgba(0,0,0,0.25);")
    overlay.setGeometry(parent.rect())
    overlay_label = QtWidgets.QLabel("", overlay)
    overlay_label.setStyleSheet("color: white; font-weight: 800; background: transparent;")
    overlay_label.setAlignment(QtCore.Qt.AlignCenter)
    overlay_label.setWordWrap(True)
    overlay_label.setGeometry(0, 0, parent.width(), parent.height())
    overlay.hide()
    return overlay, overlay_label


MAIN_STYLESHEET = """
* { font-family: "Segoe UI"; font-size: 9pt; }
QMainWindow, QDialog { background: #f5f7fa; color: #1b1b1b; }
QWidget { color: #1b1b1b; }
QGroupBox {
    background: #ffffff; color: #1b1b1b; border: 1px solid #e1e5eb;
    border-radius: 8px; padding: 10px; margin-top: 12px; font-weight: 600;
}
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
QLabel { color: #3b3b3b; }
QLineEdit, QPlainTextEdit, QTextEdit, QDateTimeEdit, QTimeEdit, QDoubleSpinBox, QSpinBox, QComboBox {
    background: #ffffff; color: #1b1b1b; selection-background-color: #cfe4ff;
    selection-color: #1b1b1b; border: 1px solid #d1d5db; border-radius: 6px;
    padding: 5px 8px;
}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QDateTimeEdit:focus, QTimeEdit:focus, QDoubleSpinBox:focus, QSpinBox:focus, QComboBox:focus {
    border: 1px solid #4387f5;
}
QPushButton {
    background: #f3f7fc; color: #1b1b1b; border: 1px solid #d7dce3;
    border-radius: 6px; padding: 6px 12px; min-height: 28px; min-width: 64px; font-weight: 600;
}
QPushButton:hover { background: #e9f2ff; border-color: #91baff; }
QPushButton:pressed { background: #d8e8ff; }
QPushButton:disabled { background: #f3f3f3; border-color: #e5e5e5; color: #999999; }
QPushButton[primary="true"] { background: #2563eb; border-color: #2563eb; color: #ffffff; }
QPushButton[primary="true"]:hover { background: #1d4ed8; border-color: #1d4ed8; }
QTableWidget {
    background: #ffffff; alternate-background-color: #f8f9fb; color: #1b1b1b;
    gridline-color: #edf0f4; border: 1px solid #e1e5eb; border-radius: 7px;
}
QTableWidget::item { color: #1b1b1b; padding: 4px 6px; }
QTableWidget::item:selected { background: #e5f1ff; color: #1b1b1b; }
QHeaderView::section { background: #f3f5f8; color: #333333; padding: 8px 7px; border: 0; border-bottom: 1px solid #e1e5eb; font-weight: 600; }
QHeaderView::section:vertical { background: #f8f9fb; color: #555555; padding: 4px; border: 0; }
QTableCornerButton::section { background: #f3f5f8; border: 0; }
QTableWidget QHeaderView::vertical { background: transparent; }
QCheckBox { color: #333333; spacing: 7px; }
QRadioButton { spacing: 7px; }
QTabWidget::pane { border: 1px solid #e1e5eb; background: #ffffff; border-radius: 8px; top: -1px; }
QTabBar::tab {
    background: transparent; color: #4b5563; padding: 9px 16px; min-height: 26px;
    min-width: 84px; border: 0; border-bottom: 2px solid transparent;
    margin-right: 3px; font-weight: 600; text-align: center;
}
QTabBar::tab:hover { background: #f1f5f9; color: #1b1b1b; }
QTabBar::tab:selected { background: #ffffff; color: #1d4ed8; border-bottom-color: #2563eb; }
QStatusBar { background: #f5f7fa; color: #333333; }
QScrollBar:vertical { background: transparent; width: 12px; margin: 2px; }
QScrollBar::handle:vertical { background: #c9ced6; border-radius: 5px; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: #aeb5bf; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { background: transparent; height: 12px; margin: 2px; }
QScrollBar::handle:horizontal { background: #c9ced6; border-radius: 5px; min-width: 28px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QToolTip { background: #ffffff; color: #1b1b1b; border: 1px solid #b6c8e5; padding: 5px 7px; }
"""
