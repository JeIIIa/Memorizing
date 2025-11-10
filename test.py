import random
import sys
from PySide6.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QLineEdit,
    QMessageBox,
    QDialog,
    QApplication,
    QCheckBox,
    QWidget,
    QGroupBox,
    QScrollArea
)
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt
from manager import DateBase

class TrainingWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Повторение слов")
        self.setWindowIcon(QIcon('Icons//Repeat.svg'))
        self.setModal(True)
        self.setMinimumSize(400, 500)
        
        self.words = []
        self.current_word_index = 0
        self.correct_answers = 0
        self.total_questions = 0
        
        self.init_ui()
        self.load_categories()

    def init_ui(self):
        main_layout = QVBoxLayout()
        
        # Инструкция
        self.lb_instruction = QLabel("Выберите категории слов для повторения:")
        main_layout.addWidget(self.lb_instruction)
        
        # Область с чекбоксами категорий
        self.scroll_area = QScrollArea()
        self.scroll_widget = QWidget()
        self.categories_layout = QVBoxLayout(self.scroll_widget)
        self.scroll_area.setWidget(self.scroll_widget)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setMaximumHeight(200)
        main_layout.addWidget(self.scroll_area)
        
        # Чекбокс "Все категории"
        self.cb_all = QCheckBox("Все категории")
        self.cb_all.stateChanged.connect(self.toggle_all_categories)
        main_layout.addWidget(self.cb_all)
        
        # Кнопка начала тренировки
        self.btn_start = QPushButton("Начать повторение")
        self.btn_start.setIcon(QIcon("Icons//Repeat.svg"))
        self.btn_start.clicked.connect(self.start_training)
        main_layout.addWidget(self.btn_start)
        
        # Виджет для тренировки (изначально скрыт)
        self.training_widget = QWidget()
        training_layout = QVBoxLayout(self.training_widget)
        
        # Прогресс
        self.lb_progress = QLabel("")
        training_layout.addWidget(self.lb_progress)
        
        # Вопрос
        self.lb_question = QLabel("")
        self.lb_question.setStyleSheet("font-size: 14pt; font-weight: bold;")
        self.lb_question.setAlignment(Qt.AlignCenter)
        training_layout.addWidget(self.lb_question)
        
        # Поле для ответа
        self.input_answer = QLineEdit()
        self.input_answer.setPlaceholderText("Введите перевод...")
        self.input_answer.returnPressed.connect(self.check_answer)
        training_layout.addWidget(self.input_answer)
        
        # Кнопки для тренировки
        btn_layout = QHBoxLayout()
        self.btn_check = QPushButton("Проверить")
        self.btn_check.setIcon(QIcon("Icons//Check.svg"))
        self.btn_check.clicked.connect(self.check_answer)
        
        self.btn_skip = QPushButton("Пропустить")
        self.btn_skip.setIcon(QIcon("Icons//Skip.svg"))
        self.btn_skip.clicked.connect(self.next_word)
        
        self.btn_hint = QPushButton("Подсказка")
        self.btn_hint.setIcon(QIcon("Icons//Hint.svg"))
        self.btn_hint.clicked.connect(self.show_hint)
        
        btn_layout.addWidget(self.btn_check)
        btn_layout.addWidget(self.btn_skip)
        btn_layout.addWidget(self.btn_hint)
        training_layout.addLayout(btn_layout)
        
        # Результат
        self.lb_result = QLabel("")
        self.lb_result.setStyleSheet("font-size: 12pt;")
        self.lb_result.setAlignment(Qt.AlignCenter)
        training_layout.addWidget(self.lb_result)
        
        # Кнопка завершения
        self.btn_finish = QPushButton("Завершить тренировку")
        self.btn_finish.setIcon(QIcon("Icons//Finish.svg"))
        self.btn_finish.clicked.connect(self.finish_training)
        self.btn_finish.hide()
        training_layout.addWidget(self.btn_finish)
        
        main_layout.addWidget(self.training_widget)
        self.training_widget.hide()
        
        self.setLayout(main_layout)

    def load_categories(self):
        """Загрузка категорий из базы данных"""
        categories = DateBase.get_categories()
        self.category_checkboxes = []
        
        for category in categories:
            cb = QCheckBox(category[0])
            self.categories_layout.addWidget(cb)
            self.category_checkboxes.append(cb)

    def toggle_all_categories(self, state):
        """Выбрать/снять все категории"""
        for cb in self.category_checkboxes:
            cb.setChecked(state == Qt.Checked)

    def get_selected_categories(self):
        """Получить выбранные категории"""
        if self.cb_all.isChecked():
            return [cb.text() for cb in self.category_checkboxes]
        else:
            return [cb.text() for cb in self.category_checkboxes if cb.isChecked()]

    def start_training(self):
        """Начать тренировку"""
        selected_categories = self.get_selected_categories()
        
        if not selected_categories:
            QMessageBox.warning(self, 'Ошибка!', 'Выберите хотя бы одну категорию!')
            return
        
        # Получаем слова из выбранных категорий
        all_words = DateBase.get_words()
        self.words = [word for word in all_words if word[2] in selected_categories]
        
        if not self.words:
            QMessageBox.warning(self, 'Ошибка!', 'В выбранных категориях нет слов!')
            return
        
        # Перемешиваем слова
        random.shuffle(self.words)
        self.current_word_index = 0
        self.correct_answers = 0
        self.total_questions = len(self.words)
        
        # Показываем виджет тренировки
        self.training_widget.show()
        self.btn_start.hide()
        self.scroll_area.hide()
        self.cb_all.hide()
        self.lb_instruction.hide()
        
        self.show_next_word()

    def show_next_word(self):
        """Показать следующее слово"""
        if self.current_word_index >= len(self.words):
            self.finish_training()
            return
            
        current_word = self.words[self.current_word_index]
        self.current_word = current_word
        
        # Случайно выбираем, спрашивать слово или перевод
        if random.choice([True, False]):
            self.mode = "word_to_desc"
            self.lb_question.setText(f"Что означает слово: '{current_word[0]}'?")
            self.correct_answer = current_word[1].lower()
        else:
            self.mode = "desc_to_word"
            self.lb_question.setText(f"Какое слово соответствует описанию: '{current_word[1]}'?")
            self.correct_answer = current_word[0].lower()
        
        self.input_answer.clear()
        self.lb_result.clear()
        self.input_answer.setFocus()
        
        # Обновляем прогресс
        progress = f"Вопрос {self.current_word_index + 1} из {self.total_questions}\nПравильных ответов: {self.correct_answers}"
        self.lb_progress.setText(progress)

    def check_answer(self):
        """Проверить ответ"""
        user_answer = self.input_answer.text().strip().lower()
        
        if not user_answer:
            QMessageBox.warning(self, 'Ошибка!', 'Введите ответ!')
            return
        
        if user_answer == self.correct_answer:
            self.correct_answers += 1
            self.lb_result.setText("✓ Правильно!")
            self.lb_result.setStyleSheet("color: green; font-size: 12pt;")
        else:
            self.lb_result.setText(f"✗ Неправильно! Правильный ответ: {self.correct_answer}")
            self.lb_result.setStyleSheet("color: red; font-size: 12pt;")
        
        self.current_word_index += 1
        
        # Ждем немного перед следующим вопросом
        if self.current_word_index < len(self.words):
            from PySide6.QtCore import QTimer
            QTimer.singleShot(2000, self.show_next_word)
        else:
            self.btn_finish.show()

    def next_word(self):
        """Пропустить текущее слово"""
        self.lb_result.setText(f"Пропущено! Правильный ответ: {self.correct_answer}")
        self.lb_result.setStyleSheet("color: orange; font-size: 12pt;")
        
        self.current_word_index += 1
        
        from PySide6.QtCore import QTimer
        if self.current_word_index < len(self.words):
            QTimer.singleShot(1500, self.show_next_word)
        else:
            self.btn_finish.show()

    def show_hint(self):
        """Показать подсказку"""
        if self.mode == "word_to_desc":
            answer = self.correct_answer
        else:
            answer = self.correct_answer
            
        hint = answer[:3] + "..." if len(answer) > 3 else answer
        self.lb_result.setText(f"Подсказка: {hint}")
        self.lb_result.setStyleSheet("color: blue; font-size: 12pt;")

    def finish_training(self):
        """Завершить тренировку"""
        score = self.correct_answers
        total = self.total_questions
        percentage = (score / total) * 100 if total > 0 else 0
        
        result_text = f"Тренировка завершена!\n\n"
        result_text += f"Правильных ответов: {score} из {total}\n"
        result_text += f"Результат: {percentage:.1f}%"
        
        if percentage >= 80:
            result_text += "\n\nОтличный результат! 🎉"
        elif percentage >= 60:
            result_text += "\n\nХороший результат! 👍"
        else:
            result_text += "\n\nПродолжайте тренироваться! 💪"
        
        QMessageBox.information(self, "Результаты тренировки", result_text)
        self.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TrainingWindow()
    window.show()
    app.exec()