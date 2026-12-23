"""Лабораторная №5, вариант 9. Все задания в одном окне PyQt5."""

import sys

from PyQt5.QtCore import QPoint, QRect, Qt, QTimer
from PyQt5.QtGui import QColor, QPainter, QPen
from PyQt5.QtWidgets import (
    QApplication, QComboBox, QHBoxLayout, QLabel, QProgressBar, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)


class Drawing(QWidget):
    """Зажать левую кнопку мыши и протянуть: получится фигура."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(400, 180)
        self.kind = "Прямоугольник"
        self.start = None
        self.end = None
        self.shapes = []

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.start = event.pos()
            self.end = event.pos()
            self.update()

    def mouseMoveEvent(self, event):
        if self.start is not None:
            self.end = self.limit_point(event.pos())
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.start is not None:
            self.end = self.limit_point(event.pos())
            rect = QRect(self.start, self.end).normalized()
            if rect.width() > 1 and rect.height() > 1:
                self.shapes.append((self.kind, rect))
            self.start = None
            self.end = None
            self.update()

    def limit_point(self, point):
        return QPoint(max(0, min(point.x(), self.width() - 1)),
                      max(0, min(point.y(), self.height() - 1)))

    def clear(self):
        self.shapes.clear()
        self.start = None
        self.end = None
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), Qt.white)
        painter.setPen(QPen(QColor("#2155a3"), 2))
        shapes = list(self.shapes)
        if self.start is not None:
            shapes.append((self.kind, QRect(self.start, self.end).normalized()))
        for kind, rect in shapes:
            if kind == "Эллипс":
                painter.drawEllipse(rect)
            else:
                painter.drawRect(rect)


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Лабораторная №5 — вариант 9")
        self.resize(650, 720)
        layout = QVBoxLayout(self)

        # Среднее №1: кнопка и обработчик события.
        self.hello = QPushButton("Привет")
        self.message = QLabel("Нажми кнопку «Привет»")
        self.hello.clicked.connect(lambda: self.message.setText("Привет, Надежда!"))
        layout.addWidget(self.hello)
        layout.addWidget(self.message)

        # Среднее №9: смена цвета панели по кнопке.
        self.colors = ["#b9d9ff", "#bce8c1", "#ffddb0", "#e2cbff"]
        self.color = 0
        self.panel = QLabel("Цветная панель")
        self.panel.setMinimumHeight(45)
        self.panel.setAlignment(Qt.AlignCenter)
        self.panel.setStyleSheet("background-color: " + self.colors[0])
        self.color_button = QPushButton("Сменить цвет")
        self.color_button.clicked.connect(self.change_color)
        layout.addWidget(self.panel)
        layout.addWidget(self.color_button)

        # Среднее №6: таймер не блокирует обработку событий окна.
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.start_button = QPushButton("Запустить прогресс")
        self.start_button.clicked.connect(self.start_progress)
        self.timer = QTimer(self)
        self.timer.setInterval(30)
        self.timer.timeout.connect(self.next_step)
        layout.addWidget(self.progress)
        layout.addWidget(self.start_button)

        # Повышенное №9: редактируемая таблица PyQt.
        layout.addWidget(QLabel("Таблица книг: ячейки можно редактировать"))
        self.table = QTableWidget(3, 2)
        self.table.setHorizontalHeaderLabels(["Название", "Автор"])
        books = [("Капитанская дочка", "Пушкин"),
                 ("Мёртвые души", "Гоголь"), ("Детство", "Толстой")]
        for row, book in enumerate(books):
            for col, text in enumerate(book):
                self.table.setItem(row, col, QTableWidgetItem(text))
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setColumnWidth(0, 260)
        layout.addWidget(self.table)

        # Повышенное №2: рисование прямоугольников и эллипсов мышью.
        layout.addWidget(QLabel("Рисование: зажми левую кнопку мыши и протяни"))
        tools = QHBoxLayout()
        self.shape = QComboBox()
        self.shape.addItems(["Прямоугольник", "Эллипс"])
        self.drawing = Drawing()
        self.shape.currentTextChanged.connect(self.choose_shape)
        self.clear_button = QPushButton("Очистить рисунок")
        self.clear_button.clicked.connect(self.drawing.clear)
        tools.addWidget(self.shape)
        tools.addWidget(self.clear_button)
        layout.addLayout(tools)
        layout.addWidget(self.drawing)

    def change_color(self):
        self.color = (self.color + 1) % len(self.colors)
        self.panel.setStyleSheet("background-color: " + self.colors[self.color])

    def start_progress(self):
        self.progress.setValue(0)
        self.start_button.setEnabled(False)
        self.timer.start()

    def next_step(self):
        self.progress.setValue(self.progress.value() + 1)
        if self.progress.value() >= 100:
            self.timer.stop()
            self.start_button.setEnabled(True)

    def choose_shape(self, text):
        self.drawing.kind = text


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec_())
