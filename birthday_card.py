import sys, math, random
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QGraphicsOpacityEffect, QScrollArea
)
from PyQt5.QtCore import (
    Qt, QTimer, QPropertyAnimation, QRect,
    QEasingCurve, QPointF, QRectF
)
from PyQt5.QtGui import (
    QPainter, QColor, QFont, QPen, QBrush,
    QLinearGradient, QRadialGradient, QPainterPath,
    QConicalGradient
)

# ─── Confetti ────────────────────────────────────────────────────────────────

class ConfettiParticle:
    COLORS = ["#FF6B9D","#FFD93D","#6BCB77","#4D96FF",
              "#C77DFF","#FF8E53","#00CED1","#FF6B6B"]
    def __init__(self, w, h):
        self.x = random.uniform(0, w)
        self.y = random.uniform(-60, 0)
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(3, 7)
        self.rot = random.uniform(0, 360)
        self.rot_v = random.uniform(-6, 6)
        self.size = random.uniform(7, 15)
        self.color = QColor(random.choice(self.COLORS))
        self.alpha = 1.0

    def update(self, h):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.07
        self.rot += self.rot_v
        if self.y > h * 0.75:
            self.alpha = max(0, self.alpha - 0.025)
        return self.alpha > 0


class ConfettiLayer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.particles = []
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

    def burst(self):
        w, h = self.width(), self.height()
        self.particles = [ConfettiParticle(w, h) for _ in range(140)]
        self._timer.start(16)

    def _tick(self):
        h = self.height()
        self.particles = [p for p in self.particles if p.update(h)]
        self.update()
        if not self.particles:
            self._timer.stop()

    def paintEvent(self, e):
        if not self.particles:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        for pt in self.particles:
            p.save()
            p.translate(pt.x, pt.y)
            p.rotate(pt.rot)
            c = QColor(pt.color)
            c.setAlphaF(pt.alpha)
            p.setBrush(c)
            p.setPen(Qt.NoPen)
            p.drawRect(int(-pt.size/2), int(-pt.size/4), int(pt.size), int(pt.size/2))
            p.restore()
        p.end()


# ─── Cake Widget ─────────────────────────────────────────────────────────────

class CakeWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 320)
        self.flame_on = True
        self.flame_phase = 0.0
        self.smoke_y = 0.0
        self.smoke_alpha = 0.0
        self.showing_smoke = False

        self._flame_timer = QTimer(self)
        self._flame_timer.timeout.connect(self._flicker)
        self._flame_timer.start(50)

    def blow_candle(self):
        self.flame_on = False
        self.showing_smoke = True
        self.smoke_y = 0.0
        self.smoke_alpha = 0.9
        self._smoke_timer = QTimer(self)
        self._smoke_timer.timeout.connect(self._smoke_tick)
        self._smoke_timer.start(30)

    def _flicker(self):
        self.flame_phase += 0.25
        self.update()

    def _smoke_tick(self):
        self.smoke_y += 1.5
        self.smoke_alpha -= 0.025
        if self.smoke_alpha <= 0:
            self.smoke_alpha = 0
            self.showing_smoke = False
            self._smoke_timer.stop()
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        cx = w // 2

        # ── plate ──
        p.setBrush(QColor("#f0e0b0"))
        p.setPen(Qt.NoPen)
        p.drawEllipse(QRectF(cx-120, h-58, 240, 28))
        p.setBrush(QColor("#f8efc8"))
        p.drawEllipse(QRectF(cx-115, h-65, 230, 26))

        # ── bottom layer ──
        p.setBrush(QColor("#e8956d"))
        p.drawRoundedRect(QRectF(cx-100, h-140, 200, 82), 8, 8)
        p.setBrush(QColor("#f0a87c"))
        p.drawEllipse(QRectF(cx-100, h-150, 200, 24))
        p.setBrush(QColor("#e8956d"))
        p.drawEllipse(QRectF(cx-100, h-77, 200, 30))
        # stripes
        p.setPen(QPen(QColor("#d4784a"), 1.5))
        p.setOpacity(0.45)
        for dy in [25, 48]:
            p.drawLine(cx-100, h-140+dy, cx+100, h-140+dy)
        p.setOpacity(1.0)

        # ── middle layer ──
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#f0c060"))
        p.drawRoundedRect(QRectF(cx-78, h-210, 156, 75), 8, 8)
        p.setBrush(QColor("#f8d278"))
        p.drawEllipse(QRectF(cx-78, h-220, 156, 22))
        p.setPen(QPen(QColor("#d4a030"), 1.5))
        p.setOpacity(0.45)
        for dy in [25, 48]:
            p.drawLine(cx-78, h-210+dy, cx+78, h-210+dy)
        p.setOpacity(1.0)

        # ── frosting drips ──
        def drips(x0, x1, y, col):
            path = QPainterPath()
            path.moveTo(x0, y)
            step = (x1 - x0) / 8
            for i in range(9):
                mx = x0 + i * step + step/2
                my = y + 14
                ex = x0 + (i) * step
                ey = y
                path.quadTo(mx, my, ex, ey)
            p.setPen(QPen(QColor(col), 10, cap=Qt.RoundCap))
            p.drawPath(path)

        drips(cx-98, cx+98, h-140+5, "#fff6e8")
        drips(cx-78, cx+78, h-210+7, "#fff6e8")

        # ── top surface ──
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#fff4d0"))
        p.drawEllipse(QRectF(cx-78, h-222, 156, 24))

        # ── dots decoration ──
        dots = [
            (cx-65, h-115, "#c8506a"), (cx-35, h-100, "#6bb5e0"),
            (cx,    h-112, "#6ecc7a"), (cx+35, h-100, "#e0906b"),
            (cx+65, h-115, "#c8506a"),
            (cx-45, h-180, "#c8506a"), (cx-15, h-168, "#6bb5e0"),
            (cx+15, h-180, "#6ecc7a"), (cx+45, h-168, "#e0906b"),
        ]
        for (dx, dy, col) in dots:
            p.setBrush(QColor(col))
            p.drawEllipse(QPointF(dx, dy), 5, 5)

        # ── text on cake ──
        # p.setPen(QColor("#8a5030"))
        # p.setFont(QFont("Georgia", 9, italic=True))
        # p.drawText(QRectF(cx-70, h-200, 140, 20), Qt.AlignCenter, "Happy Birthday!")

        # ── candle ──
        g = QLinearGradient(cx-13, 0, cx+13, 0)
        g.setColorAt(0, QColor("#f890b0"))
        g.setColorAt(0.5, QColor("#f060a0"))
        g.setColorAt(1, QColor("#f890b0"))
        p.setBrush(QBrush(g))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(QRectF(cx-13, h-278, 26, 64), 5, 5)
        # candle top oval
        p.setBrush(QColor("#f8b0d0"))
        p.drawEllipse(QRectF(cx-13, h-282, 26, 10))
        # candle stripes
        p.setPen(QPen(QColor("#fff"), 2.5))
        p.setOpacity(0.45)
        for dy in [15, 30, 45]:
            p.drawLine(cx-13, h-278+dy, cx+13, h-278+dy)
        p.setOpacity(1.0)
        # wick
        p.setPen(QPen(QColor("#6a4020"), 2, cap=Qt.RoundCap))
        p.drawLine(cx, h-282, cx, h-295)

        # ── flame ──
        if self.flame_on:
            phase = self.flame_phase
            sx = 1.0 + 0.08 * math.sin(phase)
            sy = 1.0 + 0.06 * math.cos(phase * 0.8)
            fy = h - 315
            # outer glow
            glow = QRadialGradient(cx, fy + 10, 20)
            glow.setColorAt(0, QColor(255, 200, 50, 80))
            glow.setColorAt(1, QColor(255, 120, 0, 0))
            p.setBrush(QBrush(glow))
            p.setPen(Qt.NoPen)
            p.drawEllipse(QRectF(cx-22, fy-8, 44, 44))
            # flame body
            p.save()
            p.translate(cx, fy + 16)
            p.scale(sx, sy)
            path = QPainterPath()
            path.moveTo(0, -18)
            path.cubicTo(10, -10, 10, 8, 0, 16)
            path.cubicTo(-10, 8, -10, -10, 0, -18)
            p.setBrush(QColor("#f0a030"))
            p.drawPath(path)
            # inner flame
            p.scale(0.55, 0.65)
            p.setBrush(QColor("#ffe060"))
            p.drawPath(path)
            # core
            p.scale(0.45, 0.5)
            p.setBrush(QColor("#fff8c0"))
            p.drawPath(path)
            p.restore()

        # ── smoke ──
        if self.showing_smoke and self.smoke_alpha > 0:
            for i, (ox, oy) in enumerate([(0, 0), (-5, -8), (5, -15)]):
                c = QColor(150, 150, 150, int(self.smoke_alpha * 180 * (1 - i*0.2)))
                p.setBrush(c)
                p.setPen(Qt.NoPen)
                r = 5 + i * 2
                p.drawEllipse(QPointF(cx + ox, h - 296 - self.smoke_y + oy), r, r)

        p.end()


# ─── Wish Letter Dialog ───────────────────────────────────────────────────────

class WishLetter(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowFlags(Qt.FramelessWindowHint)
        self._build()

    def _build(self):
        self.setFixedSize(600, 700)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.card = QWidget(self)
        self.card.setFixedSize(600, 700)
        self.card.setStyleSheet("""
            QWidget {
                background: #fffdf4;
                border-radius: 15px;
                border: 0px solid #d4b870;
            }
        """)

        inner = QVBoxLayout(self.card)
        inner.setContentsMargins(56, 58, 56, 50)
        inner.setSpacing(14)

        header = QLabel("Dear Nicole,")
        header.setStyleSheet("""
            font-family: Georgia, serif;
            font-size: 30px;
            font-weight: bold;
            color: #6b3e0e;
            border-bottom: 1px solid #c9b07a;
            padding-bottom: 5px;
        """)
        inner.addWidget(header)

        body_text = [
            "On this very special day, the world celebrates the wonderful "
            "person you are. Your laughter brightens every room, your kindness "
            "touches every heart, and your spirit inspires everyone lucky "
            "enough to know you.",

            "May this year bring you everything your heart desires — "
            "adventures that take your breath away, moments that make you "
            "smile from ear to ear, and love that wraps around you like "
            "the warmest hug.",

            "You deserve every beautiful thing life has to offer. Here's to "
            "YOU, Nicole — may all your wishes come true, starting with the "
            "one you just made right now. 🎂✨"
        ]

        for para in body_text:
            lbl = QLabel(para)
            lbl.setWordWrap(True)
            lbl.setStyleSheet("""
                font-family: Georgia, serif;
                font-size: 23px;
                color: #4a3318;
                line-height: 160%;
            """)
            inner.addWidget(lbl)

        sig = QLabel("With all the love in the world,\n— Zhi Ti 🎈")
        sig.setStyleSheet("""
            font-family: Georgia, serif;
            font-size: 23px;
            font-style: italic;
            color: #8a5c1e;
            margin-top: 8px;
        """)
        inner.addWidget(sig)

        inner.addStretch()

        close_btn = QPushButton("Close 💌")
        close_btn.setStyleSheet("""
            QPushButton {
                background: #f0c060;
                color: #4a2a08;
                font-size: 18px;
                font-weight: bold;
                border: none;
                border-radius: 14px;
                padding: 10px;
            }
            QPushButton:hover { background: #e0a840; }
        """)
        close_btn.clicked.connect(self.hide)
        inner.addWidget(close_btn)
        inner.addStretch()

        layout.addWidget(self.card)

    def show_animated(self):
        self.setWindowOpacity(0)
        self.show()
        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(600)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.start()


# ─── Main Window ─────────────────────────────────────────────────────────────

class BirthdayWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎂 Happy Birthday Nicole!")
        self.setFixedSize(500, 620)
        self.setStyleSheet("background: #1a1230;")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        title = QLabel("🎉 Happy Birthday, Nicole! 🎉")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            color: #FFD93D;
            font-size: 28px;
            font-weight: bold;
            font-family: Georgia, serif;
        """)
        layout.addWidget(title)

        self.cake = CakeWidget()
        self.cake.setMinimumHeight(360)
        layout.addWidget(self.cake)

        self.blow_btn = QPushButton("💨  Blow out the candle!")
        self.blow_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #FF6B9D, stop:1 #FF8E53);
                color: white;
                font-size: 20px;
                font-weight: bold;
                border: none;
                border-radius: 14px;
                padding: 15px;
            }
            QPushButton:hover { background: #FF8E53; }
            QPushButton:disabled { opacity: 0.4; }
        """)
        self.blow_btn.clicked.connect(self._blow)
        layout.addWidget(self.blow_btn)

        # Confetti layer (on top of everything)
        self.confetti = ConfettiLayer(self)
        self.confetti.setGeometry(0, 0, 500, 620)
        self.confetti.raise_()

        # Wish letter (separate top-level window)
        self.letter = WishLetter()
        self.letter.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.letter.setAttribute(Qt.WA_TranslucentBackground)

    def _blow(self):
        self.blow_btn.setEnabled(False)
        self.blow_btn.setText("✨  Wish made!")
        self.cake.blow_candle()
        self.confetti.burst()
        QTimer.singleShot(2000, self._show_letter)

    def _show_letter(self):
        # Centre letter over main window
        geo = self.geometry()
        lx = geo.x() + (geo.width() - 600) // 2
        ly = geo.y() + (geo.height() - 720) // 2
        self.letter.move(lx, ly)
        self.letter.show_animated()


# ─── Run ──────────────────────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = BirthdayWindow()
    # Centre on screen
    screen = app.primaryScreen().geometry()
    win.move(
        screen.center().x() - win.width() // 2,
        screen.center().y() - win.height() // 2
    )
    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()