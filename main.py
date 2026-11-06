from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QLabel, QGridLayout, \
     QLineEdit, QPushButton, QLabel, QMainWindow, QTableWidget, \
     QTableWidgetItem, QDialog, QVBoxLayout, QComboBox, QToolBar,\
     QStatusBar, QMessageBox

from PyQt6.QtGui import QAction, QIcon
from dotenv import load_dotenv
import os
import sys
import mysql.connector


load_dotenv()
DATABASE_PASSWORD = os.getenv('DATABASE_PASSWORD')


class DatabaseConnection:
    def __init__(self, host = 'localhost', user = 'root', password = DATABASE_PASSWORD, database = 'school'):
        self.host = host
        self.user = user
        self.password = password
        self.database = database


    def connect(self):
        conn = mysql.connector.connect(host = self.host, user = self.user, 
                                       password = self.password, database = self.database)
        return conn


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Student Manangement System')
        self.setMinimumSize(800, 600)

        file_menu_item = self.menuBar().addMenu('&File')
        help_menu_item = self.menuBar().addMenu('&Help')
        edit_menu_item = self.menuBar().addMenu('&Edit')

        add_student_action = QAction(QIcon('icons/add.png'), 'Add Student', self)
        add_student_action.triggered.connect(self.insert)
        file_menu_item.addAction(add_student_action)
        
        about_action = QAction('About', self)
        help_menu_item.addAction(about_action)
        about_action.triggered.connect(self.about)

        search_action = QAction(QIcon('icons/search.png'), 'Search', self)
        search_action.triggered.connect(self.search)
        edit_menu_item.addAction(search_action)


        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(('ID', 'name', 'Course', 'Phone'))
        self.table.verticalHeader().setVisible(False)

        self.setCentralWidget(self.table)

        # Create toolbar and add toolbar elements
        toolbar = QToolBar()
        toolbar.setMovable(True)
        self.addToolBar(toolbar)

        toolbar.addAction(add_student_action)
        toolbar.addAction(search_action)

        # create Status bar and add status bar elements
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)

        # Detect a cell click
        self.table.cellClicked.connect(self.cell_clicked)


    def cell_clicked(self):
        edit_button = QPushButton('Edit Record')
        edit_button.clicked.connect(self.edit)

        delete_button = QPushButton('Delete Record')
        delete_button.clicked.connect(self.delete)

        children = self.findChildren(QPushButton)
        if children:
            for child in children:
                self.statusbar.removeWidget(child)

        self.statusbar.addWidget(edit_button)
        self.statusbar.addWidget(delete_button)


    def edit(self):
        dialog = EditDialog()
        dialog.exec()


    def delete(self):
        dialog = DeleteDialog()
        dialog.exec()



    def load_database(self):
        conn = DatabaseConnection().connect()
        cur = conn.cursor()

        cur.execute("SELECT * FROM students")
        result = cur.fetchall()
        self.table.setRowCount(0)
        for row_number, row_data in enumerate(result):
            self.table.insertRow(row_number)
            for column_number, data in enumerate(row_data):
                self.table.setItem(row_number, column_number, QTableWidgetItem(str(data)))

        conn.close()

    def insert(self):
        dialog = InsertDialog()
        dialog.exec()


    def search(self):
        dialog = SearchDialog()
        dialog.exec()


    def about(self):
        dialog = AboutDialog()
        dialog.exec()


class InsertDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Insert Student Data')
        self.setFixedWidth(300)
        self.setFixedHeight(300)

        layout = QVBoxLayout()

        self.student_name = QLineEdit()
        self.student_name.setPlaceholderText('Name')
        layout.addWidget(self.student_name)

        self.course_name = QComboBox()
        courses = ['Biology', 'Math', 'Astronomy', 'Physics']
        self.course_name.addItems(courses)
        layout.addWidget(self.course_name)

        self.phone_number = QLineEdit()
        self.phone_number.setPlaceholderText('Phone Number')
        layout.addWidget(self.phone_number)

        submit_button = QPushButton('Add student')
        submit_button.clicked.connect(self.add_student)
        layout.addWidget(submit_button)


        self.setLayout(layout)


    def add_student(self):
        name = self.student_name.text()
        course = self.course_name.itemText(self.course_name.currentIndex())
        phone_number = self.phone_number.text()

        conn = DatabaseConnection().connect()

        cur = conn.cursor()
        cur.execute('INSERT INTO students (name, course, mobile) VALUES (%s, %s, %s)', (name, course, phone_number))

        conn.commit()
        cur.close()
        conn.close()

        main_window.load_database()


class SearchDialog(QDialog):
    def __init__(self):
        super().__init__()
         
        layout = QVBoxLayout()

        self.setWindowTitle('Search Student Data')
        self.setFixedWidth(300)
        self.setFixedHeight(300)

        self.search_name = QLineEdit()
        self.search_name.setPlaceholderText('Enter student name')
        layout.addWidget(self.search_name)

        search_button = QPushButton('Search student')
        search_button.clicked.connect(self.search_student)
        layout.addWidget(search_button)

        self.setLayout(layout)


    def search_student(self):
        student_name = self.search_name.text()

        conn = DatabaseConnection().connect()
        cur = conn.cursor()

        cur.execute("SELECT * FROM students WHERE name = %s", (student_name,))
        result = cur.fetchall()

        items = main_window.table.findItems(student_name, Qt.MatchFlag.MatchFixedString)

        for item in items:
            #print(item)
            main_window.table.item(item.row(), 1).setSelected(True)

        cur.close()
        conn.close()


class EditDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Update Student Data')
        self.setFixedWidth(300)
        self.setFixedHeight(300)

        layout = QVBoxLayout()

        # Get student name from selected row
        index = main_window.table.currentRow()
        student_name = main_window.table.item(index, 1).text()

        # Get id from selected row
        self.student_id = main_window.table.item(index, 0).text()

        # Add a student name widget
        self.student_name = QLineEdit(student_name)
        self.student_name.setPlaceholderText('Name')
        layout.addWidget(self.student_name)

        # Add a course name widget
        course_name = main_window.table.item(index, 2).text()
        self.course_name = QComboBox()
        courses = ['Biology', 'Math', 'Astronomy', 'Physics']
        self.course_name.addItems(courses)
        self.course_name.setCurrentText(course_name)
        layout.addWidget(self.course_name)

        # Add a phone number widget
        phone = main_window.table.item(index, 3).text()
        self.phone_number = QLineEdit(phone)
        self.phone_number.setPlaceholderText('Phone Number')
        layout.addWidget(self.phone_number)

        # Add a submit button
        submit_button = QPushButton('Update')
        submit_button.clicked.connect(self.update_student)
        layout.addWidget(submit_button)


        self.setLayout(layout)


    def update_student(self):
        conn = DatabaseConnection().connect()
        cur = conn.cursor()
        cur.execute("UPDATE students SET name = %s, course = %s, mobile = %s WHERE id = %s", 
                    (self.student_name.text(), 
                     self.course_name.itemText(self.course_name.currentIndex()), 
                     self.phone_number.text(), self.student_id))

        conn.commit()
        cur.close()
        conn.close()

        # Refresh the table
        main_window.load_database()
    
        
class DeleteDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Update Student Data')

        layout = QGridLayout()
        confirmation = QLabel('Are you sure you want to delete this record?')
        yes = QPushButton('Yes')
        no = QPushButton('No')

        layout.addWidget(confirmation, 0, 0, 1, 2)
        layout.addWidget(yes, 1, 0)
        layout.addWidget(no, 1, 1)

        self.setLayout(layout)

        yes.clicked.connect(self.delete_student)


    def delete_student(self):
        index = main_window.table.currentRow()
        student_id = main_window.table.item(index, 0).text()

        conn = DatabaseConnection().connect()
        cur = conn.cursor()
        cur.execute("DELETE from students WHERE id = %s", (student_id,))

        conn.commit()
        cur.close()
        conn.close

        main_window.load_database()

        self.close()

        confirmation_widget = QMessageBox()
        confirmation_widget.setWindowTitle('Success')
        confirmation_widget.setText('Record successfully deleted')
        confirmation_widget.exec()


class AboutDialog(QMessageBox):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('About')
        content = """This app was created as part of the Udemy Python Mega Course."""

        self.setText(content)


app = QApplication(sys.argv)
main_window = MainWindow()
main_window.show()
main_window.load_database()
sys.exit(app.exec())