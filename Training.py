import random
from PySide6.QtWidgets import (
    QVBoxLayout, QPushButton, QLabel, 
    QLineEdit, QMessageBox, QDialog,
    QCheckBox
)
from PySide6.QtGui import QIcon
from PySide6.QtCore import QTimer
from manager import DateBase


class TrainingWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Повторение слов")
        self.setWindowIcon(QIcon('Icons//Repeat.svg'))
        
        self.words = []
        self.current_index = 0
        self.correct = 0
        
        self.label = QLabel("Выберите категории:")
        categories = DateBase.get_categories()
        self.checkboxes = []
        for category in categories:
            cb = QCheckBox(category[0])
            self.checkboxes.append(cb)
        
        self.start_btn = QPushButton("Начать")
        self.start_btn.clicked.connect(self.start)
        
        self.question_label = QLabel("")
        
        self.answer_input = QLineEdit()
        self.answer_input.setPlaceholderText("Введите ответ")
        
        self.check_btn = QPushButton("Проверить")
        self.check_btn.clicked.connect(self.check)
        
        self.result_label = QLabel("")
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        
        for cb in self.checkboxes:
            layout.addWidget(cb)
        
        layout.addWidget(self.start_btn)
        layout.addWidget(self.question_label)
        layout.addWidget(self.answer_input)
        layout.addWidget(self.check_btn)
        layout.addWidget(self.result_label)
        
        self.setLayout(layout)
        
        self.hide_training()

    def hide_training(self):
        self.question_label.hide()
        self.answer_input.hide()
        self.check_btn.hide()
        self.result_label.hide()

    def show_training(self):
        self.question_label.show()
        self.answer_input.show()
        self.check_btn.show()
        self.result_label.show()
        self.label.hide()
        for cb in self.checkboxes:
            cb.hide()
        self.start_btn.hide()

    def start(self):
        selected_categories = []
        for cb in self.checkboxes:
            if cb.isChecked():
                selected_categories.append(cb.text())
        
        if not selected_categories:
            QMessageBox.warning(self, 'Ошибка!', 'Выберите категории!')
            return
        
        all_words = DateBase.get_words()
        self.words = [word for word in all_words if word[2] in selected_categories]
        
        if not self.words:
            QMessageBox.warning(self, 'Ошибка!', 'В этих категориях нет слов!')
            return
        
        random.shuffle(self.words)
        self.current_index = 0
        self.correct = 0
        
        self.show_training()
        self.next_question()

    def next_question(self):
        if self.current_index >= len(self.words):
            self.finish()
            return
            
        word = self.words[self.current_index]

        self.question_label.setText(f"Какое слово соответствует описанию:  '{word[1].lower()}'?")
        self.right_answer = word[0].lower()
        
        self.answer_input.clear()
        self.result_label.clear()
        self.answer_input.setFocus()

    def check(self):
        answer = self.answer_input.text().strip().lower()
        
        if not answer:
            QMessageBox.warning(self, 'Ошибка!', 'Введите ответ!')
            return
        
        if answer == self.right_answer:
            self.correct += 1
            self.result_label.setText("Правильно! ✓")
        else:
            self.result_label.setText(f"Неправильно! Правильно: {self.right_answer}")

        self.current_index += 1
        QTimer.singleShot(1000, self.next_question)

    def finish(self):
        total = len(self.words)
        
        result = f"Тренировка завершена!\n"
        result += f"Правильных ответов: {self.correct} из {total}\n"
        
        QMessageBox.information(self, "Результат", result)
        self.accept()