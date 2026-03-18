import pickle
import os
from abc import ABC, abstractmethod


# Абстрактный класс
class Person(ABC):
    def __init__(self, name):
        self._name = name

    @abstractmethod
    def get_role(self):
        pass

    def get_name(self):
        return self._name


# Наследование
class Librarian(Person):
    def get_role(self):
        return "Библиотекарь"


class Reader(Person):
    def __init__(self, name):
        super().__init__(name)
        self.__borrowed_books = []

    def get_role(self):
        return "Читатель"

    def get_borrowed_books(self):
        return self.__borrowed_books.copy()

    def borrow_book(self, book_title):
        if book_title not in self.__borrowed_books:
            self.__borrowed_books.append(book_title)

    def return_book(self, book_title):
        if book_title in self.__borrowed_books:
            self.__borrowed_books.remove(book_title)


class Book:
    def __init__(self, title, author):
        self.__title = title
        self.__author = author
        self.__status = "доступна"

    def get_title(self):
        return self.__title

    def get_author(self):
        return self.__author

    def get_status(self):
        return self.__status

    def set_status(self, status):
        self.__status = status


class Library:
    def __init__(self):
        self.__books = []
        self.__readers = []
        self.__librarians = [Librarian("admin")]
        self.filename = "library.pkl"
        self.load_data()

    def add_book(self, title, author):
        for book in self.__books:
            if book.get_title().lower() == title.lower():
                return False, "Книга уже есть"
        self.__books.append(Book(title, author))
        self.save_data()
        return True, "Книга добавлена"

    def remove_book(self, title):
        for i in range(len(self.__books)):
            if self.__books[i].get_title().lower() == title.lower():
                self.__books.pop(i)
                self.save_data()
                return True, "Книга удалена"
        return False, "Книга не найдена"

    def add_reader(self, name):
        for reader in self.__readers:
            if reader.get_name().lower() == name.lower():
                return False, "Читатель уже есть"
        self.__readers.append(Reader(name))
        self.save_data()
        return True, "Читатель добавлен"

    def get_all_books(self):
        return self.__books

    def get_available_books(self):
        return [b for b in self.__books if b.get_status() == "доступна"]

    def get_all_readers(self):
        return self.__readers

    def get_all_librarians(self):
        return self.__librarians

    def find_reader(self, name):
        for reader in self.__readers:
            if reader.get_name().lower() == name.lower():
                return reader
        return None

    def find_librarian(self, name):
        for lib in self.__librarians:
            if lib.get_name().lower() == name.lower():
                return lib
        return None

    def borrow_book(self, reader_name, book_title):
        reader = self.find_reader(reader_name)
        if not reader:
            return False, "Читатель не найден"

        book = None
        for b in self.__books:
            if b.get_title().lower() == book_title.lower():
                book = b
                break

        if not book:
            return False, "Книга не найдена"

        if book.get_status() == "выдана":
            return False, "Книга уже выдана"

        book.set_status("выдана")
        reader.borrow_book(book.get_title())
        self.save_data()
        return True, "Книга выдана"

    def return_book(self, reader_name, book_title):
        reader = self.find_reader(reader_name)
        if not reader:
            return False, "Читатель не найден"

        book = None
        for b in self.__books:
            if b.get_title().lower() == book_title.lower():
                book = b
                break

        if not book:
            return False, "Книга не найдена"

        if book.get_status() == "доступна":
            return False, "Книга уже в библиотеке"

        reader_books = reader.get_borrowed_books()
        found = False
        for b in reader_books:
            if b.lower() == book.get_title().lower():
                found = True
                actual_title = b
                break

        if not found:
            return False, "У читателя нет этой книги"

        book.set_status("доступна")
        reader.return_book(actual_title)
        self.save_data()
        return True, "Книга возвращена"

    def get_reader_books(self, reader_name):
        reader = self.find_reader(reader_name)
        return reader.get_borrowed_books() if reader else []

    def save_data(self):
        data = {
            "books": [{"title": b.get_title(), "author": b.get_author(), "status": b.get_status()} 
                     for b in self.__books],
            "readers": [{"name": r.get_name(), "books": r.get_borrowed_books()} 
                       for r in self.__readers],
            "librarians": [{"name": l.get_name()} for l in self.__librarians]
        }
        with open(self.filename, "wb") as f:
            pickle.dump(data, f)

    def load_data(self):
        if not os.path.exists(self.filename):
            return
        try:
            with open(self.filename, "rb") as f:
                data = pickle.load(f)

            self.__books = []
            for b in data.get("books", []):
                book = Book(b["title"], b["author"])
                book.set_status(b["status"])
                self.__books.append(book)

            self.__readers = []
            for r in data.get("readers", []):
                reader = Reader(r["name"])
                for book in r.get("books", []):
                    reader.borrow_book(book)
                self.__readers.append(reader)

            self.__librarians = [Librarian(l["name"]) for l in data.get("librarians", [Librarian("admin")])]
            print("Данные загружены")
        except:
            print("Ошибка загрузки")


def main():
    lib = Library()

    while True:
        print("\n1. Библиотекарь\n2. Читатель\n3. Выход")
        choice = input("Выбор: ")

        if choice == "1":
            name = input("Имя: ")
            librarian = lib.find_librarian(name)
            if not librarian:
                print("Доступ только для admin")
                continue

            while True:
                print("\n1. Добавить книгу\n2. Удалить книгу\n3. Добавить читателя\n4. Все книги\n5. Все читатели\n6. Назад")
                cmd = input("Выбор: ")

                if cmd == "1":
                    title = input("Название: ")
                    author = input("Автор: ")
                    print(lib.add_book(title, author)[1])
                elif cmd == "2":
                    title = input("Название: ")
                    print(lib.remove_book(title)[1])
                elif cmd == "3":
                    name = input("Имя читателя: ")
                    print(lib.add_reader(name)[1])
                elif cmd == "4":
                    for b in lib.get_all_books():
                        print(f"{b.get_title()} - {b.get_author()} ({b.get_status()})")
                elif cmd == "5":
                    for r in lib.get_all_readers():
                        print(f"{r.get_name()}: {', '.join(r.get_borrowed_books())}")
                elif cmd == "6":
                    break

        elif choice == "2":
            name = input("Ваше имя: ")
            reader = lib.find_reader(name)
            if not reader:
                print("Читатель не найден")
                continue

            while True:
                print("\n1. Доступные книги\n2. Взять книгу\n3. Вернуть книгу\n4. Мои книги\n5. Назад")
                cmd = input("Выбор: ")

                if cmd == "1":
                    for b in lib.get_available_books():
                        print(f"{b.get_title()} - {b.get_author()}")
                elif cmd == "2":
                    title = input("Название: ")
                    print(lib.borrow_book(reader.get_name(), title)[1])
                elif cmd == "3":
                    title = input("Название: ")
                    print(lib.return_book(reader.get_name(), title)[1])
                elif cmd == "4":
                    for b in lib.get_reader_books(reader.get_name()):
                        print(b)
                elif cmd == "5":
                    break

        elif choice == "3":
            lib.save_data()
            print("До свидания!")
            break


if __name__ == "__main__":
    main()
