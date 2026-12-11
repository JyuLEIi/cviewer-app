from PyQt6.QtWidgets import QWidget, QMenu, QGraphicsDropShadowEffect
from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, QRect, QSize, Qt
from PyQt6.QtGui import QColor


class AnimatedWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.animation = QPropertyAnimation(self, b"windowOpacity")
        self.animation.setDuration(300)
        self._animation_running = False
        self._visible_state = False  # Track logical visibility

        # Ensure widget stays alive
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)

    def showEvent(self, event):
        if not self._visible_state:
            self._visible_state = True
            self._start_show_animation()
        super().showEvent(event)

    def closeEvent(self, event):
        if self._visible_state:
            event.ignore()
            self._start_hide_animation()
        else:
            super().closeEvent(event)

    def _start_show_animation(self):
        self.setWindowOpacity(0.0)
        self.animation.stop()
        self.animation.setStartValue(0.0)
        self.animation.setEndValue(1.0)
        self.animation.finished.connect(self._on_show_finished)
        self.animation.start()

    def _start_hide_animation(self):
        self._visible_state = False
        self.animation.stop()
        self.animation.setStartValue(1.0)
        self.animation.setEndValue(0.0)
        self.animation.finished.connect(self._on_hide_finished)
        self.animation.start()

    def _on_show_finished(self):
        self.animation.finished.disconnect()
        self._animation_running = False
        self.raise_()
        self.activateWindow()

    def _on_hide_finished(self):
        self.animation.finished.disconnect()
        self._animation_running = False
        self.hide()
        self.setWindowOpacity(1.0)  # Reset for next show

    def show(self):
        if not self._visible_state and not self._animation_running:
            self._animation_running = True
            super().show()

    def close(self):
        if self._visible_state and not self._animation_running:
            self._start_hide_animation()


class AnimatedMenu(QMenu):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(200)
        self.animation.setEasingCurve(QEasingCurve.Type.OutQuad)

    def showEvent(self, event):
        start_rect = QRect(self.pos(), QSize(0, 0))
        end_rect = self.geometry()
        self.animation.setStartValue(start_rect)
        self.animation.setEndValue(end_rect)
        self.animation.start()
        super().showEvent(event)


def apply_shadow(widget):
    shadow = QGraphicsDropShadowEffect()
    shadow.setBlurRadius(15)
    shadow.setColor(QColor(0, 0, 0, 150))
    shadow.setOffset(3, 3)
    widget.setGraphicsEffect(shadow)