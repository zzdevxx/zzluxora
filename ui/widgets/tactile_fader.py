"""
tactile_fader.py | grandMA3 Tactile Stage Lighting Console Fader Widget
Custom QWidget implementation with illuminated groove rails, analog calibration tick marks,
tactile ribbed cap, and precision DMX readout (0-255).
"""

from __future__ import annotations

from ui.qt_compat import (
    HAS_QT, QWidget, QVBoxLayout, QLabel, QLineEdit, QInputDialog,
    Qt, Signal, QRectF, QPointF, QPainter, QColor, QPen, QBrush, QLinearGradient, QFont,
    QPolygonF
)
from ui.styles import Theme


class TactileFader(QWidget if HAS_QT else object):
    """
    High-precision stage lighting fader emulating grandMA3 console hardware.
    Features illuminated LED track groove, tactile cap with center notch,
    analog calibration scale, and direct DMX value input.
    """
    valueChanged = Signal(int, int)  # (channel_id, new_value)

    def __init__(
        self,
        channel_id: int,
        label: str = "",
        initial_value: int = 0,
        is_master: bool = False,
        parent: QWidget | None = None,
    ):
        if not HAS_QT: return
        super().__init__(parent)
        self.channel_id = channel_id
        self.label_text = label if label else ("MASTER" if is_master else f"Ch {channel_id}")
        self.fixture_tag = ""
        self._value = max(0, min(255, initial_value))
        self.is_master = is_master
        self.is_dragging = False

        if is_master:
            self.setFixedWidth(68)
            self.setMinimumHeight(275)
            # The master is the dominant control and keeps its fixed height, so
            # it stays taller than the channel strip at every resolution.
            self.setMaximumHeight(275)
            self.cap_width = 38
            self.cap_height = 42
            self.track_width = 3
            self.top_margin = 22
            self.bottom_margin = 52
        else:
            self.setFixedWidth(52)
            # Scaled up for precise tactile response and grandMA3 pro console feel.
            # The ceiling stays below the master's 275px so the master remains
            # the dominant control at every resolution.
            self.setMinimumHeight(230)
            self.setMaximumHeight(255)
            self.cap_width = 30
            self.cap_height = 34
            self.track_width = 3
            self.top_margin = 18
            self.bottom_margin = 48

    @property
    def value(self) -> int:
        return self._value

    @value.setter
    def value(self, val: int) -> None:
        clamped = max(0, min(255, int(val)))
        if clamped != self._value:
            self._value = clamped
            self.update()
            self.valueChanged.emit(self.channel_id, self._value)

    def set_value_silent(self, val: int) -> None:
        """Sets fader value without emitting valueChanged signal (prevents loopback)."""
        clamped = max(0, min(255, int(val)))
        if clamped != self._value:
            self._value = clamped
            self.update()

    def set_fixture_tag(self, tag: str) -> None:
        """Sets descriptive patch tag (e.g. 'AL36-1:DIM') above fader."""
        if self.fixture_tag != tag:
            self.fixture_tag = tag
            self.update()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            pos = event.position()
            # 1. Click on [X] quick-zero clear button
            if hasattr(self, "_btn_zero_rect") and self._btn_zero_rect.contains(pos):
                self.value = 0
                return

            # 2. Click on bottom value readout box -> open direct input dialog
            if hasattr(self, "_val_box_rect") and self._val_box_rect.contains(pos):
                self._open_direct_input()
                return

            self.is_dragging = True
            self._update_from_mouse_y(pos.y())

    def mouseMoveEvent(self, event) -> None:
        if self.is_dragging:
            self._update_from_mouse_y(event.position().y())

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self.is_dragging = False

    def wheelEvent(self, event) -> None:
        """Adjust the value only with a modifier held; otherwise let it scroll.

        The faders sit inside a horizontally scrollable deck. Taking every wheel
        event here meant an ordinary scroll across the mixer silently rewrote
        DMX levels, so a stray trackpad gesture during a service changed the
        rig. Requiring Ctrl (or Shift) keeps wheel-to-scroll working and makes a
        value change deliberate.
        """
        modifiers = event.modifiers()
        if not (modifiers & (Qt.ControlModifier | Qt.ShiftModifier)):
            event.ignore()
            return

        delta = 5 if event.angleDelta().y() > 0 else -5
        self.value = self._value + delta
        event.accept()

    def mouseDoubleClickEvent(self, event) -> None:
        self._open_direct_input()

    def _open_direct_input(self) -> None:
        val, ok = QInputDialog.getInt(
            self,
            f"Set Nilai DMX: {self.label_text}",
            "Nilai DMX (0 - 255):",
            self._value,
            0,
            255,
            1,
        )
        if ok:
            self.value = val

    def _track_y_bounds(self) -> tuple[float, float]:
        """Returns (y_top, y_bottom) for the center of the cap."""
        y_top = float(self.top_margin + self.cap_height / 2)
        y_bottom = float(self.height() - self.bottom_margin - self.cap_height / 2)
        return y_top, y_bottom

    def _update_from_mouse_y(self, mouse_y: float) -> None:
        """Map a vertical position to a DMX value, ignoring presses outside the track.

        Only positions inside the track band change the value. A press in the
        strip below the track (where the value readout and the [X] button live)
        previously clamped to the track bottom and therefore wrote DMX 0, so
        aiming for a low level such as 1, 5 or 10 blacked the channel out
        instead. On the master fader that strip was 47 percent of the track, so
        the master could not be dragged below roughly DMX 63 at all.
        """
        y_top, y_bottom = self._track_y_bounds()
        track_len = y_bottom - y_top
        if track_len <= 0:
            return

        if mouse_y < y_top:
            self.value = 255
        elif mouse_y > y_bottom:
            # Outside the track: leave the value untouched rather than forcing 0.
            return
        else:
            norm = 1.0 - ((mouse_y - y_top) / track_len)
            self.value = int(round(norm * 255.0))

    def _cap_center_y(self) -> float:
        y_top, y_bottom = self._track_y_bounds()
        track_len = y_bottom - y_top
        norm = self._value / 255.0
        return y_bottom - (norm * track_len)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        cx = w / 2.0
        y_top, y_bottom = self._track_y_bounds()

        # 1. Background fill
        painter.fillRect(0, 0, w, h, QColor(Theme.BG_ROOT))

        # 2. Header Label (Top)
        # The header states which fader this is: a channel number, a fixture tag,
        # or MASTER. That is a label, not a status, so it stays neutral. The
        # master is told apart by its taller column and its own value readout
        # below, which is where the amber carries meaning; painting the word
        # "MASTER" amber as well duplicated the signal with decoration.
        painter.setPen(QColor(Theme.TEXT_SECONDARY))
        if self.is_master:
            painter.setFont(QFont("Inter", 8, QFont.Bold))
            header_str = "MASTER"
        elif self.fixture_tag:
            painter.setFont(QFont("JetBrains Mono", 7, QFont.Bold))
            header_str = self.fixture_tag
        else:
            painter.setFont(QFont("Inter", 8, QFont.Bold))
            header_str = f"{self.channel_id}"

        painter.drawText(
            QRectF(1, 3, w - 2, 16),
            Qt.AlignCenter,
            header_str,
        )

        # Analog calibration scale: dense minor ticks on both sides, long
        # quarter ticks with engraved labels, like the printed MA fader strip.
        track_len = y_bottom - y_top
        scale_labels = {1.0: "FL", 0.5: "50", 0.0: "0"}
        painter.setFont(QFont("JetBrains Mono", 7, QFont.Bold))

        for index in range(17):
            step = index / 16.0
            ty = y_bottom - (step * track_len)
            is_major = index % 4 == 0
            is_quarter = index % 2 == 0 and not is_major
            if is_major:
                painter.setPen(QPen(QColor(Theme.TICK_MAJOR), 1.5))
                tick_w = 9
            elif is_quarter:
                painter.setPen(QPen(QColor(Theme.TICK_MINOR), 1.2))
                tick_w = 6
            else:
                painter.setPen(QPen(QColor(Theme.TICK_MINOR), 1.0))
                tick_w = 4

            painter.drawLine(QPointF(cx - 4 - tick_w, ty), QPointF(cx - 4, ty))
            painter.drawLine(QPointF(cx + 4, ty), QPointF(cx + 4 + tick_w, ty))

            if is_major and step in scale_labels:
                painter.setPen(QColor(Theme.TEXT_MUTED))
                label_rect = QRectF(0, ty - 6, max(12.0, cx - 15), 12)
                painter.drawText(label_rect, Qt.AlignRight | Qt.AlignVCenter, scale_labels[step])

        # Diamond marks the centre detent, the same reference point the
        # physical strip prints between two faders.
        mid_y = y_bottom - (0.5 * track_len)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(Theme.TICK_MAJOR))
        painter.drawPolygon(QPolygonF([
            QPointF(cx + 17, mid_y - 2.5),
            QPointF(cx + 19.5, mid_y),
            QPointF(cx + 17, mid_y + 2.5),
            QPointF(cx + 14.5, mid_y),
        ]))

        # 4. Recessed Fader Rail
        track_rect = QRectF(cx - self.track_width / 2.0, y_top - 3, self.track_width, track_len + 6)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(Theme.SURFACE_TROUGH))
        painter.drawRoundedRect(track_rect, self.track_width / 2.0, self.track_width / 2.0)

        # Cut inner shadow so the rail reads as a groove, not a painted line.
        painter.setPen(QPen(QColor(Theme.SURFACE_VOID), 1))
        painter.drawLine(QPointF(cx, y_top - 2), QPointF(cx, y_bottom + 2))

        # 5. Level indicator: a restrained lit segment. Colour is reserved for
        # the master; channels stay neutral so the desk does not glow 512 times.
        cap_y = self._cap_center_y()
        led_height = y_bottom - cap_y
        if led_height > 0:
            accent_base = QColor(Theme.ACCENT_AMBER if self.is_master else Theme.TEXT_MUTED)
            if not self.is_master:
                accent_base.setAlpha(170)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(accent_base))
            painter.drawRect(QRectF(cx - 1, cap_y, 2, led_height))

        # 6. Tactile Ribbed Fader Cap
        cap_left = cx - self.cap_width / 2.0
        cap_top = cap_y - self.cap_height / 2.0
        cap_rect = QRectF(cap_left, cap_top, self.cap_width, self.cap_height)

        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0, 90))
        painter.drawRoundedRect(cap_rect.adjusted(-1.5, 2.0, 1.5, 2.5), 5, 5)

        grad = QLinearGradient(cap_left, cap_top, cap_left, cap_top + self.cap_height)
        grad.setColorAt(0.0, QColor(Theme.FADER_CAP_TOP))
        grad.setColorAt(0.45, QColor(Theme.SURFACE_CAP))
        grad.setColorAt(1.0, QColor(Theme.FADER_CAP_BOT))

        painter.setBrush(QBrush(grad))
        painter.setPen(QPen(QColor(Theme.BORDER_STRONG), 1))
        painter.drawRoundedRect(cap_rect, 4, 4)

        # Full-width grip ribs, each groove one highlight over one shadow.
        rib_inset = 3.0
        rib_y = cap_top + 6.0
        rib_bottom = cap_top + self.cap_height - 6.0
        while rib_y <= rib_bottom:
            painter.setPen(QPen(QColor(Theme.FADER_RIB_HIGHLIGHT), 1))
            painter.drawLine(
                QPointF(cap_left + rib_inset, rib_y - 0.5),
                QPointF(cap_left + self.cap_width - rib_inset, rib_y - 0.5),
            )
            painter.setPen(QPen(QColor(Theme.FADER_RIB_SHADOW), 1))
            painter.drawLine(
                QPointF(cap_left + rib_inset, rib_y + 0.5),
                QPointF(cap_left + self.cap_width - rib_inset, rib_y + 0.5),
            )
            rib_y += 3.0

        # Painted index line marks the exact level.
        painter.setPen(QPen(QColor(Theme.TEXT_PRIMARY), 2))
        painter.drawLine(
            QPointF(cap_left + 4, cap_y),
            QPointF(cap_left + self.cap_width - 4, cap_y),
        )

        # 7. Bottom Value Box (0-255 Readout)
        self._val_box_rect = QRectF(4, h - self.bottom_margin + 4, w - 8, 20)
        painter.setPen(QPen(QColor(Theme.BORDER_SUBTLE), 1))
        painter.setBrush(QColor(Theme.SURFACE_INPUT))
        painter.drawRoundedRect(self._val_box_rect, 3, 3)

        painter.setFont(QFont("JetBrains Mono", 9 if not self.is_master else 11, QFont.Bold))
        painter.setPen(QColor(Theme.ACCENT_AMBER if self.is_master else Theme.TEXT_PRIMARY))
        painter.drawText(self._val_box_rect, Qt.AlignCenter, f"{self._value}")

        # 8. [CLR] Quick-Zero Clear Button at bottom
        btn_w = 26 if self.is_master else 22
        self._btn_zero_rect = QRectF(cx - btn_w / 2.0, h - 20, btn_w, 15)
        if self._value > 0:
            painter.setBrush(QColor(Theme.FADER_CLEAR_BG))
            painter.setPen(QPen(QColor(Theme.COLOR_DANGER), 1))
            painter.drawRoundedRect(self._btn_zero_rect, 3, 3)
            painter.setFont(QFont("Inter", 8, QFont.Bold))
            painter.setPen(QColor(Theme.COLOR_DANGER))
            painter.drawText(self._btn_zero_rect, Qt.AlignCenter, "X")
        else:
            painter.setBrush(QColor(Theme.SURFACE_INPUT))
            painter.setPen(QPen(QColor(Theme.BORDER_SUBTLE), 1))
            painter.drawRoundedRect(self._btn_zero_rect, 3, 3)
            painter.setFont(QFont("Inter", 8, QFont.Bold))
            painter.setPen(QColor(Theme.TEXT_MUTED))
            painter.drawText(self._btn_zero_rect, Qt.AlignCenter, "X")

        painter.end()
