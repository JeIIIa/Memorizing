import sys
from manager import DateBase
from Training import TrainingWindow
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLineEdit,
    QComboBox,
    QTableWidget,
    QHeaderView,
    QTableWidgetItem,
    QInputDialog,
    QMessageBox
)
from PySide6.QtGui import QIcon


class MainWindow(QMainWindow):

    def __init__(self):
        DateBase.create_datebase()
        super().__init__()
        self.setWindowTitle("Словарь")
        self.setWindowIcon(QIcon("Icons//Dictionary.svg"))

        self.input1 = QLineEdit()
        self.input2 = QLineEdit()
        self.input3 = QComboBox()
        self.table_words = QTableWidget()

        self.input1.setPlaceholderText("Введите слово")
        self.input2.setPlaceholderText("Введите описание")
        self.input3.setPlaceholderText("Выберите категорию")
    
        self.table_words.setColumnCount(3)
        self.table_words.setHorizontalHeaderLabels(["Слово", "Описание слова", "Категория слова"])
        self.table_words.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_words.setEditTriggers(QTableWidget.NoEditTriggers)

        self.btn1 = QPushButton('Добавить слово')
        self.btn1.setIcon(QIcon("Icons//add.svg"))
        self.btn1.clicked.connect(self.add_word_to_table)

        self.btn2 = QPushButton('Удалить слово')
        self.btn2.setIcon(QIcon("Icons//Delete.svg"))
        self.btn2.clicked.connect(self.delete_word)

        self.btn3 = QPushButton('Добавить категорию')
        self.btn3.setIcon(QIcon("Icons//add.svg"))
        self.btn3.clicked.connect(self.add_category)

        self.btn4 = QPushButton('Повторение слов')
        self.btn4.setIcon(QIcon("Icons//Repeat.svg"))
        self.btn4.clicked.connect(self.start_training)

        main_layout = QVBoxLayout()
        input_layout = QVBoxLayout()
        button_layout = QHBoxLayout()

        input_layout.addWidget(self.input1)
        input_layout.addWidget(self.input2)
        input_layout.addWidget(self.input3)

        button_layout.addWidget(self.btn1)
        button_layout.addWidget(self.btn3)
        button_layout.addWidget(self.btn2)
        button_layout.addWidget(self.btn4)

        main_layout.addLayout(input_layout)
        main_layout.addLayout(button_layout)
        main_layout.addWidget(self.table_words)

        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        self.load_words()
        self.load_categories()

    def start_training(self):
        if DateBase.get_words():

            training_dialog = TrainingWindow(self)
            training_dialog.exec()
        else:
            QMessageBox.warning(self, 'Ошибка!', 'Нет слов для повторения')
    
    def add_word_to_table(self):
        word = self.input1.text()
        description = self.input2.text()
        category = self.input3.currentText()
        row_position = self.table_words.rowCount()
        if word and description and category:
            self.table_words.insertRow(row_position)
            self.table_words.setItem(row_position, 0, QTableWidgetItem(word))
            self.table_words.setItem(row_position, 1, QTableWidgetItem(description))
            self.table_words.setItem(row_position, 2, QTableWidgetItem(category))
            self.input1.clear()
            self.input2.clear()
            DateBase.add_word(word, description, category)
        else:
            QMessageBox.warning(self, 'Ошибка!', 'Не оставляйте пустые строки!')
        

    def load_words(self):
        for i in DateBase.get_words():
            row_position = self.table_words.rowCount()
            self.table_words.insertRow(row_position)
            self.table_words.setItem(row_position, 0, QTableWidgetItem(i[0]))
            self.table_words.setItem(row_position, 1, QTableWidgetItem(i[1]))
            self.table_words.setItem(row_position, 2, QTableWidgetItem(i[2]))
    
    def load_categories(self):
        for i in DateBase.get_categories():
            self.input3.addItem(i[0])

    def add_category(self):
        while True:
            text, ok = QInputDialog.getText(self, 'Добавление категории', 'Введите название категории')
            if ok:
                if text:
                    if DateBase.check_category(text):
                        DateBase.add_category(text)
                        self.input3.addItem(text)
                    else:
                        QMessageBox.warning(self, 'Ошибка!', 'Такая категория уже есть!')
                else:
                    QMessageBox.warning(self, 'Ошибка!', 'Категория не может быть пустой!')
            else:
                break

    def delete_word(self):
        current_row = self.table_words.currentRow()
        if current_row >= 0:
            word = self.table_words.item(current_row, 0).text()
            self.table_words.removeRow(current_row)
            DateBase.remove_word(word)
        else:
            QMessageBox.warning(self, 'Ошибка!', 'Выберите слово для удаления')
        

        
app = QApplication(sys.argv)
window = MainWindow()
window.show()
app.exec()
