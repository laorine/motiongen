"""
Tora Trajectory GUI – Prototype
Interface pour dessiner une trajectoire et l'exporter au format Tora.

Espace logique : 256×256 (coordonnées Tora)
Espace visuel  : widget de taille libre, avec mise à l'échelle automatique.
Toutes les coordonnées stockées et exportées sont en espace 256×256.

"""

import sys
import math
from pathlib import Path
from datetime import datetime
from typing import Optional

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTextEdit, QFileDialog, QComboBox,
    QFrame, QSizePolicy, QToolButton, QButtonGroup,
    QMessageBox, QSlider, QSpinBox, QProgressBar,
)
from PySide6.QtCore import Qt, QPointF, QRectF, Signal, QTimer, QThread
from PySide6.QtGui import (
    QPainter, QPen, QColor, QBrush, QPainterPath, QFont,
)

from tora_ssh import generate_video_async


# ─── Constante logique ─────────────────────────────────────────────────────────

LOGICAL_SIZE = 256   # espace de coordonnées Tora : 256×256


# ─── Palette & Style ──────────────────────────────────────────────────────────

DARK_BG      = "#0d0f14"
PANEL_BG     = "#13161e"
SURFACE      = "#1a1e2b"
SURFACE2     = "#222638"
ACCENT       = "#6c63ff"
ACCENT_GLOW  = "#8b84ff"
ACCENT_DIM   = "#3d3880"
SUCCESS      = "#22d3a0"
WARNING      = "#f5a623"
ERROR        = "#ff5f7e"
TEXT_PRI     = "#e8eaf0"
TEXT_SEC     = "#7b82a0"
TEXT_DIM     = "#454b63"
CANVAS_BG    = "#0a0c12"
GRID_COLOR   = "#151824"
BORDER_COLOR = "#2a2f45"
STROKE_COLOR = "#6c63ff"

STYLESHEET = f"""
QMainWindow, QWidget {{
    background-color: {DARK_BG};
    color: {TEXT_PRI};
    font-family: "Inter", "Segoe UI", sans-serif;
    font-size: 13px;
}}
QFrame#panel {{
    background-color: {PANEL_BG};
    border: 1px solid {SURFACE2};
    border-radius: 12px;
}}
QLabel#title {{
    font-size: 22px;
    font-weight: 700;
    color: {TEXT_PRI};
    letter-spacing: -0.5px;
}}
QLabel#subtitle {{
    font-size: 12px;
    color: {TEXT_SEC};
    letter-spacing: 0.3px;
}}
QLabel#section_header {{
    font-size: 11px;
    font-weight: 600;
    color: {TEXT_SEC};
    letter-spacing: 1.2px;
}}
QLabel#status_label {{
    font-size: 12px;
    color: {TEXT_SEC};
    padding: 0px 4px;
}}
QTextEdit#prompt_input {{
    background-color: {SURFACE};
    border: 1px solid {SURFACE2};
    border-radius: 8px;
    padding: 10px 12px;
    color: {TEXT_PRI};
    font-size: 13px;
    selection-background-color: {ACCENT_DIM};
}}
QTextEdit#prompt_input:focus {{
    border: 1px solid {ACCENT};
}}
QTextEdit#coord_preview {{
    background-color: {SURFACE};
    border: 1px solid {SURFACE2};
    border-radius: 8px;
    padding: 10px 12px;
    color: {SUCCESS};
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 11px;
    selection-background-color: {ACCENT_DIM};
}}
QPushButton#primary_btn {{
    background-color: {ACCENT};
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: 600;
}}
QPushButton#primary_btn:hover   {{ background-color: {ACCENT_GLOW}; }}
QPushButton#primary_btn:pressed {{ background-color: {ACCENT_DIM};  }}
QPushButton#primary_btn:disabled {{ background-color: {SURFACE2}; color: {TEXT_DIM}; }}
QPushButton#secondary_btn {{
    background-color: {SURFACE};
    color: {TEXT_PRI};
    border: 1px solid {SURFACE2};
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: 500;
}}
QPushButton#secondary_btn:hover   {{ background-color: {SURFACE2}; border-color: {ACCENT_DIM}; }}
QPushButton#secondary_btn:pressed {{ background-color: {ACCENT_DIM}; }}
QPushButton#danger_btn {{
    background-color: transparent;
    color: {ERROR};
    border: 1px solid {ERROR};
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: 500;
}}
QPushButton#danger_btn:hover {{ background-color: rgba(255, 95, 126, 0.12); }}
QToolButton#tool_btn {{
    background-color: {SURFACE};
    color: {TEXT_SEC};
    border: 1px solid {SURFACE2};
    border-radius: 8px;
    padding: 8px;
    font-size: 18px;
    min-width: 40px;
    min-height: 40px;
}}
QToolButton#tool_btn:hover   {{ background-color: {SURFACE2}; color: {TEXT_PRI}; }}
QToolButton#tool_btn:checked {{ background-color: {ACCENT_DIM}; color: {ACCENT_GLOW}; border-color: {ACCENT}; }}
QComboBox#shape_combo {{
    background-color: {SURFACE};
    color: {TEXT_PRI};
    border: 1px solid {SURFACE2};
    border-radius: 8px;
    padding: 8px 12px;
    min-height: 36px;
}}
QComboBox#shape_combo:hover {{ border-color: {ACCENT_DIM}; }}
QComboBox QAbstractItemView {{
    background-color: {SURFACE};
    color: {TEXT_PRI};
    border: 1px solid {SURFACE2};
    selection-background-color: {ACCENT_DIM};
}}
QSlider::groove:horizontal {{ background: {SURFACE2}; height: 4px; border-radius: 2px; }}
QSlider::handle:horizontal {{ background: {ACCENT}; width: 16px; height: 16px; margin: -6px 0; border-radius: 8px; }}
QSlider::sub-page:horizontal {{ background: {ACCENT}; border-radius: 2px; }}
QSpinBox {{
    background-color: {SURFACE};
    color: {TEXT_PRI};
    border: 1px solid {SURFACE2};
    border-radius: 6px;
    padding: 4px 8px;
}}
QScrollBar:vertical {{ background: {SURFACE}; width: 6px; border-radius: 3px; }}
QScrollBar::handle:vertical {{ background: {SURFACE2}; border-radius: 3px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
"""


# ─── Canvas Widget ─────────────────────────────────────────────────────────────

class DrawingCanvas(QWidget):
    """
    Canvas interactif.

    • L'utilisateur dessine dans l'espace visuel (widget de taille libre).
    • La zone active est un carré 256×256 px logiques, affiché centré et
      mis à l'échelle pour remplir le widget (en conservant le ratio 1:1).
    • Toutes les coordonnées émises via drawing_changed sont déjà converties
      en espace logique [0, 255].
    """

    drawing_changed = Signal(list)   # list[tuple[int,int]] en coords logiques

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 400)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setCursor(Qt.CrossCursor)

        # Points en espace LOGIQUE (0-255)
        self._logical_points: list[QPointF] = []
        # Pour le mode forme : points logiques de la preview
        self._shape_preview: list[QPointF] = []

        self._drawing = False
        self._mode = "free"
        self._shape = "circle"
        self._shape_start_logical: QPointF | None = None

        # Glow animation
        self._glow_alpha = 30
        self._glow_dir = 1
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate_glow)
        self._timer.start(50)

    # ── Espace logique ↔ visuel ──

    def _canvas_rect(self) -> QRectF:
        """Carré centré dans le widget, aux proportions 1:1, représentant le 256×256 logique."""
        side = min(self.width(), self.height()) - 32   # 16px de marge chaque côté
        x = (self.width()  - side) / 2
        y = (self.height() - side) / 2
        return QRectF(x, y, side, side)

    def _to_logical(self, visual: QPointF) -> QPointF:
        """Convertit un point visuel (widget) → logique (0–255), clampé."""
        r = self._canvas_rect()
        lx = (visual.x() - r.x()) / r.width()  * LOGICAL_SIZE
        ly = (visual.y() - r.y()) / r.height() * LOGICAL_SIZE
        return QPointF(
            max(0.0, min(LOGICAL_SIZE - 1, lx)),
            max(0.0, min(LOGICAL_SIZE - 1, ly)),
        )

    def _to_visual(self, logical: QPointF) -> QPointF:
        """Convertit un point logique (0–255) → visuel (widget)."""
        r = self._canvas_rect()
        vx = r.x() + logical.x() / LOGICAL_SIZE * r.width()
        vy = r.y() + logical.y() / LOGICAL_SIZE * r.height()
        return QPointF(vx, vy)

    # ── API publique ──

    def set_mode(self, mode: str):
        self._mode = mode
        self.setCursor(Qt.CrossCursor)

    def set_shape(self, shape: str):
        self._shape = shape

    def clear(self):
        self._logical_points.clear()
        self._shape_preview.clear()
        self._shape_start_logical = None
        self._drawing = False
        self.update()
        self.drawing_changed.emit([])

    def get_logical_points(self) -> list[tuple[int, int]]:
        pts = self._shape_preview if self._mode == "shape" else self._logical_points
        return [(int(round(p.x())), int(round(p.y()))) for p in pts]

    # ── Événements souris ──

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        self._drawing = True
        lp = self._to_logical(QPointF(event.position()))

        if self._mode == "free":
            self._logical_points.clear()
            self._logical_points.append(lp)
        else:
            self._shape_start_logical = lp
            self._shape_preview.clear()
        self.update()

    def mouseMoveEvent(self, event):
        if not self._drawing:
            return
        lp = self._to_logical(QPointF(event.position()))

        if self._mode == "free":
            if (not self._logical_points or
                    (lp - self._logical_points[-1]).manhattanLength() > 1.0):
                self._logical_points.append(lp)
                self.drawing_changed.emit(self.get_logical_points())
        else:
            if self._shape_start_logical is not None:
                self._shape_preview = self._compute_shape_logical(
                    self._shape_start_logical, lp)
                self.drawing_changed.emit(self.get_logical_points())
        self.update()

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        self._drawing = False
        self.drawing_changed.emit(self.get_logical_points())

    # ── Calcul de formes (espace logique) ──

    def _compute_shape_logical(self, start: QPointF, end: QPointF, n=48) -> list[QPointF]:
        cx = (start.x() + end.x()) / 2
        cy = (start.y() + end.y()) / 2
        rx = abs(end.x() - start.x()) / 2
        ry = abs(end.y() - start.y()) / 2

        pts: list[QPointF] = []

        if self._shape == "circle":
            for i in range(n):
                a = 2 * math.pi * i / n
                pts.append(QPointF(cx + rx * math.cos(a), cy + ry * math.sin(a)))
            pts.append(pts[0])

        elif self._shape == "square":
            corners = [
                QPointF(start.x(), start.y()),
                QPointF(end.x(),   start.y()),
                QPointF(end.x(),   end.y()),
                QPointF(start.x(), end.y()),
            ]
            per_side = n // 4
            for a, b in zip(corners, corners[1:] + [corners[0]]):
                for j in range(per_side):
                    t = j / per_side
                    pts.append(QPointF(a.x() + t * (b.x() - a.x()),
                                       a.y() + t * (b.y() - a.y())))
            pts.append(pts[0])

        elif self._shape == "triangle":
            apex = QPointF(cx,        start.y())
            bl   = QPointF(start.x(), end.y())
            br   = QPointF(end.x(),   end.y())
            corners = [apex, br, bl]
            per_side = n // 3
            for a, b in zip(corners, corners[1:] + [corners[0]]):
                for j in range(per_side):
                    t = j / per_side
                    pts.append(QPointF(a.x() + t * (b.x() - a.x()),
                                       a.y() + t * (b.y() - a.y())))
            pts.append(pts[0])

        elif self._shape == "line":
            for i in range(n):
                t = i / (n - 1)
                pts.append(QPointF(start.x() + t * (end.x() - start.x()),
                                   start.y() + t * (end.y() - start.y())))
        return pts

    # ── Rendu ──

    def _animate_glow(self):
        self._glow_alpha += self._glow_dir * 4
        if self._glow_alpha >= 80:
            self._glow_dir = -1
        elif self._glow_alpha <= 20:
            self._glow_dir = 1
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        # ── Fond général ──
        p.fillRect(self.rect(), QColor(CANVAS_BG))

        r = self._canvas_rect()

        # ── Zone hors canvas (assombrie) ──
        outer = QColor(CANVAS_BG)
        outer.setAlpha(200)
        for zone in [
            QRectF(0, 0, self.width(), r.top()),
            QRectF(0, r.bottom(), self.width(), self.height() - r.bottom()),
            QRectF(0, r.top(), r.left(), r.height()),
            QRectF(r.right(), r.top(), self.width() - r.right(), r.height()),
        ]:
            p.fillRect(zone, QColor("#050608"))

        # ── Grille dans la zone logique ──
        pen = QPen(QColor(GRID_COLOR))
        pen.setWidth(1)
        p.setPen(pen)
        # 8 divisions → pas de 32 px logiques
        divisions = 8
        for i in range(1, divisions):
            frac = i / divisions
            # verticales
            vx = r.x() + frac * r.width()
            p.drawLine(QPointF(vx, r.top()), QPointF(vx, r.bottom()))
            # horizontales
            vy = r.y() + frac * r.height()
            p.drawLine(QPointF(r.left(), vy), QPointF(r.right(), vy))

        # ── Bordure du canvas 256×256 ──
        border_pen = QPen(QColor(BORDER_COLOR), 1.5)
        p.setPen(border_pen)
        p.setBrush(Qt.NoBrush)
        p.drawRect(r)

        # ── Label dimensions ──
        p.setPen(QColor(TEXT_DIM))
        p.setFont(QFont("Segoe UI", 9))
        p.drawText(QPointF(r.left() + 4, r.top() - 5), "256 × 256")

        # ── Croix centrale ──
        cx_l, cy_l = LOGICAL_SIZE / 2, LOGICAL_SIZE / 2
        cv = self._to_visual(QPointF(cx_l, cy_l))
        p.setPen(QPen(QColor(TEXT_DIM), 1))
        p.drawLine(QPointF(cv.x() - 10, cv.y()), QPointF(cv.x() + 10, cv.y()))
        p.drawLine(QPointF(cv.x(), cv.y() - 10), QPointF(cv.x(), cv.y() + 10))

        # ── Points à afficher (en espace logique → convertis en visuel) ──
        raw_pts = self._shape_preview if self._mode == "shape" else self._logical_points
        if not raw_pts:
            p.setPen(QColor(TEXT_DIM))
            p.setFont(QFont("Segoe UI", 12))
            p.drawText(r, Qt.AlignCenter, "Dessinez votre trajectoire ici")
            return

        vis_pts = [self._to_visual(lp) for lp in raw_pts]

        path = QPainterPath()
        path.moveTo(vis_pts[0])
        for vp in vis_pts[1:]:
            path.lineTo(vp)

        # Aura
        glow = QColor(ACCENT)
        glow.setAlpha(self._glow_alpha // 3)
        p.setPen(QPen(glow, 10, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPath(path)
        glow.setAlpha(self._glow_alpha // 2)
        p.setPen(QPen(glow, 6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPath(path)

        # Trait
        p.setPen(QPen(QColor(STROKE_COLOR), 2.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPath(path)

        # Marqueurs start / end
        if vis_pts:
            self._draw_marker(p, vis_pts[0],  raw_pts[0],  QColor(SUCCESS), "START")
        if len(vis_pts) >= 2:
            self._draw_marker(p, vis_pts[-1], raw_pts[-1], QColor(WARNING), "END")

    def _draw_marker(self, p: QPainter, vp: QPointF, lp: QPointF,
                     color: QColor, label: str):
        r = 6
        glow = QColor(color); glow.setAlpha(50)
        p.setPen(Qt.NoPen)
        p.setBrush(glow)
        p.drawEllipse(vp, r + 4, r + 4)
        p.setBrush(color)
        p.drawEllipse(vp, r, r)

        # Label + coordonnée logique
        p.setPen(color)
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        coord_str = f"{label}  ({int(round(lp.x()))},{int(round(lp.y()))})"
        p.drawText(QPointF(vp.x() + 10, vp.y() + 4), coord_str)


# ─── Traitement trajectoire ────────────────────────────────────────────────────

def resample_trajectory(points: list[tuple], n_target: int = 42) -> list[tuple[int, int]]:
    """
    Ré-échantillonne la liste de points (déjà en espace logique 256×256)
    pour obtenir exactement n_target points régulièrement espacés en arc-longueur.
    Les coordonnées restent dans [0, 255].
    """
    if len(points) < 2:
        return list(points)

    dists = [0.0]
    for i in range(1, len(points)):
        dx = points[i][0] - points[i-1][0]
        dy = points[i][1] - points[i-1][1]
        dists.append(dists[-1] + math.hypot(dx, dy))
    total = dists[-1]
    if total == 0:
        return [points[0]] * n_target

    result = []
    for k in range(n_target):
        target_d = total * k / (n_target - 1)
        for i in range(1, len(dists)):
            if dists[i] >= target_d or i == len(dists) - 1:
                seg = dists[i] - dists[i-1]
                t = 0.0 if seg == 0 else (target_d - dists[i-1]) / seg
                x = points[i-1][0] + t * (points[i][0] - points[i-1][0])
                y = points[i-1][1] + t * (points[i][1] - points[i-1][1])
                # Clamp dans [0, 255]
                result.append((
                    max(0, min(255, int(round(x)))),
                    max(0, min(255, int(round(y)))),
                ))
                break
    return result


def points_to_tora_text(points: list[tuple]) -> str:
    return "\n".join(f"{x},{y}" for x, y in points)


# ─── Fenêtre principale ────────────────────────────────────────────────────────

class ToraGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tora · Trajectory Studio")
        self.setMinimumSize(1100, 720)
        self._raw_points: list[tuple] = []    # en espace logique
        self._resampled:  list[tuple] = []    # en espace logique
        self._n_points = 42
        self._is_generating = False           # Flag de génération en cours
        self._output_base_dir = Path.home() / ".tora_output"  # Répertoire de sortie
        self._setup_ui()
        self.setStyleSheet(STYLESHEET)
        self.canvas.set_mode("free")

    # ── Construction UI ──

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)
        root.addWidget(self._build_left_panel(), stretch=0)
        root.addWidget(self._build_canvas_panel(), stretch=1)
        root.addWidget(self._build_right_panel(), stretch=0)

    def _panel(self) -> QFrame:
        f = QFrame(); f.setObjectName("panel"); return f

    def _section_label(self, text: str) -> QLabel:
        lbl = QLabel(text); lbl.setObjectName("section_header"); return lbl

    def _hdivider(self) -> QFrame:
        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setStyleSheet(f"color: {SURFACE2}; margin: 0;")
        return div

    def _build_left_panel(self) -> QWidget:
        panel = self._panel()
        panel.setFixedWidth(260)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 20, 16, 20)
        layout.setSpacing(16)

        title = QLabel("TORA"); title.setObjectName("title"); title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        sub = QLabel("Trajectory Studio"); sub.setObjectName("subtitle"); sub.setAlignment(Qt.AlignCenter)
        layout.addWidget(sub)
        layout.addSpacing(4)
        layout.addWidget(self._hdivider())

        # Prompt
        layout.addWidget(self._section_label("PROMPT"))
        self.prompt_input = QTextEdit()
        self.prompt_input.setObjectName("prompt_input")
        self.prompt_input.setPlaceholderText(
            "Décrivez la vidéo à générer…\n\nEx: A red ball bouncing on a wooden floor"
        )
        self.prompt_input.setFixedHeight(100)
        self.prompt_input.textChanged.connect(self._on_prompt_changed)
        layout.addWidget(self.prompt_input)

        # Mode
        layout.addWidget(self._section_label("MODE DE DESSIN"))
        tool_row = QHBoxLayout(); tool_row.setSpacing(6)
        self.btn_free  = self._tool_btn("✏️", "Dessin libre", checked=True)
        self.btn_shape = self._tool_btn("⬡", "Forme prédéfinie")
        self._mode_group = QButtonGroup(self)
        self._mode_group.addButton(self.btn_free)
        self._mode_group.addButton(self.btn_shape)
        self._mode_group.buttonClicked.connect(self._on_mode_changed)
        tool_row.addWidget(QLabel("Libre")); tool_row.addWidget(self.btn_free)
        tool_row.addSpacing(8)
        tool_row.addWidget(QLabel("Forme")); tool_row.addWidget(self.btn_shape)
        tool_row.addStretch()
        layout.addLayout(tool_row)

        # Forme
        self.shape_label = self._section_label("FORME")
        layout.addWidget(self.shape_label)
        self.shape_combo = QComboBox(); self.shape_combo.setObjectName("shape_combo")
        self.shape_combo.addItems(["Cercle", "Carré / Rectangle", "Triangle", "Ligne droite"])
        self.shape_combo.currentIndexChanged.connect(self._on_shape_changed)
        layout.addWidget(self.shape_combo)
        self.shape_label.hide(); self.shape_combo.hide()

        # Nombre de points
        layout.addWidget(self._section_label("POINTS DE TRAJECTOIRE"))
        pts_row = QHBoxLayout()
        self.pts_slider = QSlider(Qt.Horizontal)
        self.pts_slider.setRange(10, 120); self.pts_slider.setValue(42)
        self.pts_spin = QSpinBox()
        self.pts_spin.setRange(10, 120); self.pts_spin.setValue(42); self.pts_spin.setFixedWidth(60)
        self.pts_slider.valueChanged.connect(self._on_pts_changed)
        self.pts_spin.valueChanged.connect(self.pts_slider.setValue)
        self.pts_slider.valueChanged.connect(self.pts_spin.setValue)
        pts_row.addWidget(self.pts_slider); pts_row.addWidget(self.pts_spin)
        layout.addLayout(pts_row)

        layout.addStretch()
        layout.addWidget(self._hdivider())

        # Barre de progression (cachée par défaut)
        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: {SURFACE};
                border: 1px solid {SURFACE2};
                border-radius: 6px;
                height: 6px;
                text-align: center;
            }}
            QProgressBar::chunk {{
                background-color: {ACCENT};
                border-radius: 3px;
            }}
        """)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        # Label de statut de génération
        self.generation_status = QLabel("Prêt à générer")
        self.generation_status.setObjectName("status_label")
        self.generation_status.setStyleSheet(f"color: {TEXT_SEC}; font-size: 11px;")
        self.generation_status.setVisible(False)
        layout.addWidget(self.generation_status)

        self.btn_clear = QPushButton("Effacer le dessin")
        self.btn_clear.setObjectName("danger_btn")
        self.btn_clear.clicked.connect(self._on_clear)
        layout.addWidget(self.btn_clear)

        self.btn_export = QPushButton("💾  Exporter la trajectoire")
        self.btn_export.setObjectName("primary_btn")
        self.btn_export.setEnabled(False)
        self.btn_export.clicked.connect(self._on_export)
        layout.addWidget(self.btn_export)

        self.btn_generate = QPushButton("🚀  Générer la vidéo")
        self.btn_generate.setObjectName("primary_btn")
        self.btn_generate.setEnabled(False)
        self.btn_generate.clicked.connect(self._on_generate)
        layout.addWidget(self.btn_generate)

        return panel

    def _tool_btn(self, text: str, tip: str, checked=False) -> QToolButton:
        b = QToolButton(); b.setObjectName("tool_btn")
        b.setText(text); b.setToolTip(tip)
        b.setCheckable(True); b.setChecked(checked)
        return b

    def _build_canvas_panel(self) -> QWidget:
        panel = self._panel()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        toolbar = QWidget()
        toolbar.setStyleSheet(f"background: {PANEL_BG}; border-bottom: 1px solid {SURFACE2};")
        tb = QHBoxLayout(toolbar); tb.setContentsMargins(16, 10, 16, 10)
        canvas_title = QLabel("Canvas")
        canvas_title.setStyleSheet(f"color: {TEXT_PRI}; font-weight: 600; font-size: 14px;")
        tb.addWidget(canvas_title)

        # Badge espace logique
        badge = QLabel("espace logique 256 × 256")
        badge.setStyleSheet(
            f"color: {ACCENT_GLOW}; background: {ACCENT_DIM}; "
            f"border-radius: 4px; padding: 2px 8px; font-size: 11px; font-weight: 600;"
        )
        tb.addWidget(badge)
        tb.addStretch()

        self.status_label = QLabel("En attente de dessin…")
        self.status_label.setObjectName("status_label")
        tb.addWidget(self.status_label)
        layout.addWidget(toolbar)

        self.canvas = DrawingCanvas()
        self.canvas.drawing_changed.connect(self._on_drawing_changed)
        layout.addWidget(self.canvas, stretch=1)
        return panel

    def _build_right_panel(self) -> QWidget:
        panel = self._panel()
        panel.setFixedWidth(200)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 20, 14, 20)
        layout.setSpacing(12)

        layout.addWidget(self._section_label("TRAJECTOIRE (256×256)"))

        self.coord_preview = QTextEdit()
        self.coord_preview.setObjectName("coord_preview")
        self.coord_preview.setReadOnly(True)
        self.coord_preview.setPlaceholderText("x,y\n…")
        layout.addWidget(self.coord_preview, stretch=1)

        self.stats_label = QLabel("0 points")
        self.stats_label.setStyleSheet(f"color: {TEXT_SEC}; font-size: 11px;")
        layout.addWidget(self.stats_label)

        layout.addWidget(self._section_label("COPIER"))
        btn_copy = QPushButton("📋  Copier le texte")
        btn_copy.setObjectName("secondary_btn")
        btn_copy.clicked.connect(self._on_copy)
        layout.addWidget(btn_copy)

        return panel

    # ── Slots ──

    def _on_mode_changed(self, btn):
        is_shape = btn is self.btn_shape
        self.canvas.set_mode("shape" if is_shape else "free")
        self.shape_label.setVisible(is_shape)
        self.shape_combo.setVisible(is_shape)
        self._on_clear()

    def _on_prompt_changed(self):
        """Mets à jour l'activation du bouton de génération quand le prompt change."""
        has_prompt = bool(self.prompt_input.toPlainText().strip())
        self.btn_generate.setEnabled(has_prompt and bool(self._resampled))

    def _on_shape_changed(self, idx):
        self.canvas.set_shape(["circle", "square", "triangle", "line"][idx])

    def _on_pts_changed(self, val):
        self._n_points = val
        if self._raw_points:
            self._resampled = resample_trajectory(self._raw_points, val)
            self._update_preview()

    def _on_drawing_changed(self, pts: list[tuple]):
        self._raw_points = pts
        self._resampled = resample_trajectory(pts, self._n_points) if pts else []
        self._update_preview()
        self.btn_export.setEnabled(bool(pts))

    def _on_clear(self):
        self.canvas.clear()
        self.coord_preview.clear()
        self.stats_label.setText("0 points")
        self.status_label.setText("En attente de dessin…")
        self.status_label.setStyleSheet(f"color: {TEXT_SEC}; font-size: 12px; padding: 0px 4px;")
        self.btn_export.setEnabled(False)

    def _update_preview(self):
        if not self._resampled:
            self.coord_preview.clear()
            self.stats_label.setText("0 points")
            self.status_label.setText("En attente de dessin…")
            self.btn_generate.setEnabled(False)
            return

        preview = self._resampled[:30]
        text = points_to_tora_text(preview)
        if len(self._resampled) > 30:
            text += f"\n… ({len(self._resampled) - 30} de plus)"
        self.coord_preview.setPlainText(text)
        self.stats_label.setText(
            f"{len(self._resampled)} pts exportés\n{len(self._raw_points)} pts bruts"
        )
        self.status_label.setText(f"✓  {len(self._resampled)} points prêts")
        self.status_label.setStyleSheet(
            f"color: {SUCCESS}; font-size: 12px; padding: 0px 4px;"
        )
        
        # Activer le bouton de génération seulement s'il y a un prompt ET une trajectoire
        has_prompt = bool(self.prompt_input.toPlainText().strip())
        self.btn_generate.setEnabled(has_prompt and bool(self._resampled))

    def _on_copy(self):
        if self._resampled:
            QApplication.clipboard().setText(points_to_tora_text(self._resampled))
            self.status_label.setText("Copié dans le presse-papier !")

    def _on_export(self):
        if not self._resampled:
            return
        default_name = f"trajectory_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        path, _ = QFileDialog.getSaveFileName(
            self, "Enregistrer la trajectoire", default_name,
            "Fichier trajectoire Tora (*.txt);;Tous les fichiers (*)"
        )
        if not path:
            return
        try:
            Path(path).write_text(points_to_tora_text(self._resampled), encoding="utf-8")
            msg = QMessageBox(self)
            msg.setWindowTitle("Trajectoire exportée")
            msg.setText(
                f"<b>Fichier enregistré</b><br><br>"
                f"<span style='color:{TEXT_SEC};'>{path}</span><br><br>"
                f"{len(self._resampled)} points · espace logique 256×256"
            )
            msg.setIcon(QMessageBox.Information)
            msg.setStyleSheet(STYLESHEET + f"QMessageBox {{ background: {PANEL_BG}; }}")
            msg.exec()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible d'enregistrer :\n{e}")

    def _on_generate(self):
        """Lance la génération vidéo."""
        if self._is_generating:
            return
        
        prompt = self.prompt_input.toPlainText().strip()
        if not prompt:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer un prompt")
            return
        
        if not self._resampled:
            QMessageBox.warning(self, "Erreur", "Veuillez dessiner une trajectoire")
            return
        
        # Créer un fichier trajectoire temporaire
        temp_traj_dir = self._output_base_dir / "temp"
        temp_traj_dir.mkdir(parents=True, exist_ok=True)
        temp_traj_file = temp_traj_dir / f"trajectory_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        temp_traj_file.write_text(points_to_tora_text(self._resampled), encoding="utf-8")
        
        # Créer un répertoire de sortie unique
        output_dir = self._output_base_dir / datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Désactiver les contrôles pendant la génération
        self._is_generating = True
        self.btn_generate.setEnabled(False)
        self.btn_export.setEnabled(False)
        self.prompt_input.setReadOnly(True)
        self.canvas.setEnabled(False)
        self.pts_slider.setEnabled(False)
        self.pts_spin.setEnabled(False)
        self.btn_free.setEnabled(False)
        self.btn_shape.setEnabled(False)
        self.shape_combo.setEnabled(False)
        
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.generation_status.setVisible(True)
        self.generation_status.setText("Initialisation...")
        self.generation_status.setStyleSheet(f"color: {ACCENT}; font-size: 11px; font-weight: 600;")
        
        # Lancer la génération dans un thread
        generate_video_async(
            trajectory_file=temp_traj_file,
            prompt=prompt,
            local_output_dir=output_dir,
            on_status=self._on_generation_status,
            on_error=self._on_generation_error,
            on_complete=self._on_generation_complete,
        )

    def _on_generation_status(self, status: str):
        """Callback pour les mises à jour de statut."""
        self.generation_status.setText(status)
        self.generation_status.setStyleSheet(f"color: {ACCENT}; font-size: 11px;")

    def _on_generation_error(self, error: str):
        """Callback pour les erreurs."""
        print(f"[GUI] Erreur de génération: {error}")
        self.generation_status.setText(f"Erreur: {error}")
        self.generation_status.setStyleSheet(f"color: {ERROR}; font-size: 11px; font-weight: 600;")
        
        QMessageBox.critical(self, "Erreur de génération", error)
        
        # Réactiver les contrôles
        self._reset_generation_ui()

    def _on_generation_complete(self, video_path: Optional[Path]):
        """Callback pour la fin de la génération."""
        self._is_generating = False
        
        if video_path and video_path.exists():
            self.generation_status.setText(f"✓ Vidéo prête: {video_path.name}")
            self.generation_status.setStyleSheet(f"color: {SUCCESS}; font-size: 11px; font-weight: 600;")
            
            msg = QMessageBox(self)
            msg.setWindowTitle("Vidéo générée avec succès")
            msg.setText(
                f"<b>La vidéo a été générée et téléchargée</b><br><br>"
                f"<span style='color:{TEXT_SEC};'>{video_path}</span>"
            )
            msg.setIcon(QMessageBox.Information)
            msg.setStyleSheet(STYLESHEET + f"QMessageBox {{ background: {PANEL_BG}; }}")
            msg.exec()
        else:
            self.generation_status.setText("✗ Échec de la génération")
            self.generation_status.setStyleSheet(f"color: {ERROR}; font-size: 11px; font-weight: 600;")
            QMessageBox.warning(self, "Génération interrompue", "La vidéo n'a pas pu être générée")
        
        self._reset_generation_ui()

    def _reset_generation_ui(self):
        """Réactive les contrôles après la génération."""
        self.btn_generate.setEnabled(True)
        self.btn_export.setEnabled(bool(self._resampled))
        self.prompt_input.setReadOnly(False)
        self.canvas.setEnabled(True)
        self.pts_slider.setEnabled(True)
        self.pts_spin.setEnabled(True)
        self.btn_free.setEnabled(True)
        self.btn_shape.setEnabled(True)
        self.shape_combo.setEnabled(True)
        self.progress_bar.setVisible(False)


# ─── Entry point ───────────────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Tora Trajectory Studio")
    app.setStyle("Fusion")
    window = ToraGUI()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
    