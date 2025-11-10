import sqlite3 as sq

    
class DateBase:

    @staticmethod
    def create_datebase():
        with sq.connect('words.db') as con:
            cur = con.cursor()
            cur.execute("""CREATE TABLE IF NOT EXISTS words (
                word TEXT,
                description TEXT,
                category TEXT)""")
        with sq.connect('categories.db') as con:
            cur = con.cursor()
            cur.execute("""CREATE TABLE IF NOT EXISTS categories (
                category TEXT)""")
            
    @staticmethod
    def get_words():
        with sq.connect('words.db') as con:
            cur = con.cursor()
            cur.execute("""SELECT * FROM words""")
            return cur.fetchall()
    
    @staticmethod
    def get_categories():
        with sq.connect('categories.db') as con:
            cur = con.cursor()
            cur.execute("""SELECT * FROM categories""")
            return cur.fetchall()

    @staticmethod
    def add_word(word, description, category):
        with sq.connect('words.db') as con:
            cur = con.cursor()
            cur.execute("""INSERT INTO words (word, description, category) VALUES (?, ?, ?)""", (word, description, category))

    @staticmethod
    def add_category(category):
        with sq.connect('categories.db') as con:
            cur = con.cursor()
            cur.execute("""INSERT INTO categories (category) VALUES (?)""", (category,))
    
    @staticmethod
    def check_category(category):
        for i in DateBase.get_categories():
            if category in i:
                return False
        return True
    
    @staticmethod
    def remove_word(word):
        with sq.connect('words.db') as con:
            cur = con.cursor()
            cur.execute("""DELETE FROM words WHERE word = ?""", (word,))

    
