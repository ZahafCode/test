import sys
import sqlite3
import pandas as pd
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QHBoxLayout, QMessageBox, QFileDialog, QLabel
)

DB_NAME = "employees.db"

# ------------------------- إعداد قاعدة البيانات -------------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            position TEXT,
            salary REAL
        )
    ''')
    conn.commit()
    conn.close()

# ------------------------- التطبيق -------------------------
class EmployeeApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Employee Manager")
        self.resize(700, 500)
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        # ------------------------- جدول الموظفين -------------------------
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Position", "Salary"])
        self.layout.addWidget(self.table)

        # ------------------------- حقول الإدخال -------------------------
        form_layout = QHBoxLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Name")
        self.position_input = QLineEdit()
        self.position_input.setPlaceholderText("Position")
        self.salary_input = QLineEdit()
        self.salary_input.setPlaceholderText("Salary")
        form_layout.addWidget(QLabel("Add / Edit:"))
        form_layout.addWidget(self.name_input)
        form_layout.addWidget(self.position_input)
        form_layout.addWidget(self.salary_input)
        self.layout.addLayout(form_layout)

        # ------------------------- أزرار التحكم -------------------------
        btn_layout = QHBoxLayout()
        self.add_btn = QPushButton("Add Employee")
        self.add_btn.clicked.connect(self.add_employee)
        self.edit_btn = QPushButton("Edit Selected")
        self.edit_btn.clicked.connect(self.edit_employee)
        self.delete_btn = QPushButton("Delete Selected")
        self.delete_btn.clicked.connect(self.delete_employee)
        self.load_btn = QPushButton("Load Employees")
        self.load_btn.clicked.connect(self.load_data)
        self.export_btn = QPushButton("Export to Excel")
        self.export_btn.clicked.connect(self.export_excel)
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.load_btn)
        btn_layout.addWidget(self.export_btn)
        self.layout.addLayout(btn_layout)

        self.load_data()

    # ------------------------- تحميل البيانات -------------------------
    def load_data(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM employees")
        rows = cursor.fetchall()
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                self.table.setItem(i, j, QTableWidgetItem(str(value)))
        conn.close()

    # ------------------------- إضافة موظف -------------------------
    def add_employee(self):
        name = self.name_input.text().strip()
        position = self.position_input.text().strip()
        salary = self.salary_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Name is required")
            return
        try:
            salary_val = float(salary) if salary else 0.0
        except ValueError:
            QMessageBox.warning(self, "Error", "Salary must be a number")
            return
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO employees (name, position, salary) VALUES (?, ?, ?)",
                       (name, position, salary_val))
        conn.commit()
        conn.close()
        self.clear_inputs()
        self.load_data()

    # ------------------------- تعديل موظف -------------------------
    def edit_employee(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Error", "Select a row to edit")
            return
        emp_id = int(self.table.item(selected, 0).text())
        name = self.name_input.text().strip()
        position = self.position_input.text().strip()
        salary = self.salary_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Name is required")
            return
        try:
            salary_val = float(salary) if salary else 0.0
        except ValueError:
            QMessageBox.warning(self, "Error", "Salary must be a number")
            return
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE employees SET name=?, position=?, salary=? WHERE id=?",
            (name, position, salary_val, emp_id)
        )
        conn.commit()
        conn.close()
        self.clear_inputs()
        self.load_data()

    # ------------------------- حذف موظف -------------------------
    def delete_employee(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Error", "Select a row to delete")
            return
        emp_id = int(self.table.item(selected, 0).text())
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM employees WHERE id=?", (emp_id,))
        conn.commit()
        conn.close()
        self.load_data()

    # ------------------------- تصدير البيانات -------------------------
    def export_excel(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Excel", "", "Excel Files (*.xlsx)")
        if path:
            conn = sqlite3.connect(DB_NAME)
            df = pd.read_sql_query("SELECT * FROM employees", conn)
            df.to_excel(path, index=False)
            conn.close()
            QMessageBox.information(self, "Exported", f"Data exported to {path}")

    # ------------------------- مسح الحقول -------------------------
    def clear_inputs(self):
        self.name_input.clear()
        self.position_input.clear()
        self.salary_input.clear()

# ------------------------- بدء التطبيق -------------------------
if __name__ == "__main__":
    init_db()
    app = QApplication(sys.argv)
    window = EmployeeApp()
    window.show()
    sys.exit(app.exec_())
