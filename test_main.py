"""Проверки GUI без ручных кликов. Запуск: python -m unittest -v."""

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt5.QtCore import QPoint, Qt
from PyQt5.QtTest import QTest
from PyQt5.QtWidgets import QApplication

from main import Window


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = Window()
        self.window.show()
        self.app.processEvents()

    def tearDown(self):
        self.window.timer.stop()
        self.window.close()
        self.window.deleteLater()
        self.app.processEvents()

    def test_hello(self):
        QTest.mouseClick(self.window.hello, Qt.LeftButton)
        self.assertEqual(self.window.message.text(), "Привет, Надежда!")

    def test_colors(self):
        old = self.window.panel.styleSheet()
        for _ in range(4):
            QTest.mouseClick(self.window.color_button, Qt.LeftButton)
        self.assertEqual(self.window.panel.styleSheet(), old)
        QTest.mouseClick(self.window.color_button, Qt.LeftButton)
        self.assertNotEqual(self.window.panel.styleSheet(), old)

    def test_progress(self):
        QTest.mouseClick(self.window.start_button, Qt.LeftButton)
        self.assertTrue(self.window.timer.isActive())
        self.assertFalse(self.window.start_button.isEnabled())
        # Ускоряем таймер для проверки всех 100 реальных событий timeout.
        self.window.timer.setInterval(1)
        for _ in range(200):
            if self.window.progress.value() == 100:
                break
            QTest.qWait(10)
        self.assertEqual(self.window.progress.value(), 100)
        self.assertFalse(self.window.timer.isActive())
        self.assertTrue(self.window.start_button.isEnabled())
        QTest.mouseClick(self.window.start_button, Qt.LeftButton)
        self.assertEqual(self.window.progress.value(), 0)

    def test_table(self):
        table = self.window.table
        self.assertEqual((table.rowCount(), table.columnCount()), (3, 2))
        self.assertEqual(table.item(0, 1).text(), "Пушкин")
        table.item(0, 0).setText("Новое название")
        self.assertEqual(table.item(0, 0).text(), "Новое название")

    def test_drawing_and_clear(self):
        area = self.window.drawing
        for index, name in enumerate(["Прямоугольник", "Эллипс"]):
            self.window.shape.setCurrentIndex(index)
            # Рисуем в обратном направлении: координаты нормализуются.
            QTest.mousePress(area, Qt.LeftButton, pos=QPoint(120, 100))
            QTest.mouseRelease(area, Qt.LeftButton, pos=QPoint(20, 20))
            self.assertEqual(area.shapes[-1][0], name)
            self.assertGreater(area.shapes[-1][1].width(), 1)
        self.app.processEvents()
        self.assertFalse(area.grab().isNull())
        QTest.mouseClick(self.window.clear_button, Qt.LeftButton)
        self.assertEqual(area.shapes, [])


if __name__ == "__main__":
    unittest.main()
