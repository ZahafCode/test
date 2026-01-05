from PyQt5.QtWidgets import QApplication, QWidget, QCalendarWidget, QVBoxLayout

app = QApplication([])
win = QWidget()

layout = QVBoxLayout()

cal = QCalendarWidget()   # هذا هو التقويم

layout.addWidget(cal)
win.setLayout(layout)

win.setWindowTitle("التقويم")
win.show()

app.exec_()
