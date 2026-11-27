---
name: qt-fluent-ui
description: Design and maintain a consistent Fluent-inspired Windows desktop interface for this PyQt5 Facebook Page Manager. Use when changing views, dialogs, widgets, styles, or UI layouts.
---

# Qt Fluent-inspired UI

Use this skill for UI work in this project.

## Project context

- The application is a Windows desktop app built with PyQt5 and classic Qt Widgets.
- UI code lives in `views/`; the shared widget helpers and application-wide QSS live in `views/widgets.py`.
- `gui.py` creates the `QApplication`; do not change service/presenter behavior as part of visual-only work.
- The app is packaged with PyInstaller using `FBPageManager_TMV.spec`.

## Design direction

- Use a light, Fluent-inspired Windows desktop style: Segoe UI, calm neutral surfaces, restrained blue accent, clear hierarchy, consistent spacing, and readable status colors.
- Prefer native Qt Widgets and QSS. Do not add a UI dependency without checking maintenance, PyQt5 compatibility, packaging impact, and license suitability. In particular, `zhiyiYo/PyQt-Fluent-Widgets` is GPL-3.0 and its upstream README says commercial use requires a commercial license; do not add it to this app without explicit approval.
- Keep layouts comfortable at the existing 1400x950 window size and usable when resized. Avoid tiny fonts, clipped controls, fixed widths where stretch layouts work, and dense padding.
- Use consistent focus, hover, pressed, disabled, selected, and validation states. Keep semantic status colors distinct and ensure readable contrast.
- Keep labels and controls in Vietnamese, following existing product terminology.

## Implementation rules

- Put reusable palette, QSS, and shared styling helpers in `views/widgets.py`; apply the shared theme once from `gui.py` so dialogs receive it too.
- Avoid duplicate per-dialog style sheets. Use local styles only for one-off semantic emphasis, not to redefine the application palette.
- Preserve widget object names, signal connections, presenter contracts, table columns, and user workflows unless the task explicitly asks for behavior changes.
- For background work, use Qt signals/slots to update widgets on the GUI thread.
- When updating a screen, inspect adjacent screens/dialogs and keep the whole app visually consistent.
- Validate Python syntax and run tests when dependencies are available. If unavailable, report that limitation rather than claiming tests passed.
