from typing import Callable
from anki.anki import Anki


class TextUI:
    """
    Класс `TextUI` отвечает за взаимодействие
    с пользователем и отрисовку пользовательского интерфейса.
    """

    STOP_WORD = "СТОП"

    def __init__(self, anki: Anki):
        self._anki_game = anki
        self._is_running: bool = False

        self._command_definition: list[
            tuple[Callable[..., None], str, Callable[..., bool]]
        ] = [
            (self.start_game, "Начать игру", lambda: len(self._anki_game) > 0),
            (self.add_words, "Добавить слова", lambda: True),
            (
                self.train_until_mistake,
                "Тренировка до первой ошибки",
                lambda: len(self._anki_game) > 0,
            ),
            (self.show_words, "Показать все слова", lambda: len(self._anki_game) > 0),
            (
                self.find_translation,
                "Найти перевод слова",
                lambda: len(self._anki_game) > 0,
            ),
            (
                self.train_until_time_runs_out,
                "Тренировка на время",
                lambda: len(self._anki_game) > 0,
            ),
            (self.stop, "Выход", lambda: True),
        ]

    def stop(self) -> None:
        """Метод отвечает за обработку пункта меню «Выход»."""
        self._is_running = False

    def get_available_commands(self) -> list[tuple[Callable[..., None], str]]:
        """Возвращает доступные команды для меню."""
        commands = []
        for func, description, is_visible in self._command_definition:
            if is_visible():
                commands.append((func, description))
        return commands

    def start_game(self) -> None:
        """Метод отвечает за обработку пункта меню
        «Начать игру»
        """

        print(f"Чтобы закончить, введите {self.STOP_WORD}")

        while True:
            word = self._anki_game.get_random_word()
            print(f"Ваше слово: {word}")
            user_translation = input("Ваш перевод: ").strip()
            if user_translation.upper() == self.STOP_WORD:
                break
            is_correct = self._anki_game.check_translation(word, user_translation)
            if is_correct:
                print("Верно!")
            else:
                print(
                    "Неправильно, правильный ответ: "
                    f"{self._anki_game.get_translation(word)}"
                )

    def add_words(self) -> None:
        """
        Метод отвечает за обработку пункта меню
        «Добавить слова»
        """

        print(f"Чтобы закончить, введите {self.STOP_WORD}")
        while True:
            new_word = input("Введите слово: ")
            if new_word.strip().upper() == self.STOP_WORD:
                break

            new_translation = input("Введите перевод: ")
            if new_translation.strip().upper() == self.STOP_WORD:
                break

            self._anki_game.add_word(word=new_word, translation=new_translation)

    def train_until_mistake(self) -> None:
        """
        Метод отвечает за обработку пункта меню
        "Тренировка до первой ошибки"
        """

        print(
            "Режим: Игра до первой ошибки! "
            f"Чтобы выйти вручную, введите {self.STOP_WORD}"
        )

        training_session = self._anki_game.start_zero_mistakes_training()

        while True:
            word = training_session.get_random_word()
            print(f"Ваше слово: {word}")
            user_translation = input("Ваш перевод: ").strip()
            if user_translation.upper() == self.STOP_WORD:
                training_session.end_session()

            is_correct = training_session.check_translation(word, user_translation)
            if is_correct:
                print("Верно!")
            else:
                print(
                    "Неправильно, правильный ответ: "
                    f"{self._anki_game.get_translation(word)}"
                )
                break

        user_stat = training_session.get_stat()
        print(
            f"Итоговый счёт: {user_stat['correct_answers']}, "
            f"время игры: {user_stat['total_time']:.3f} секунд"
        )

    def show_words(self) -> None:
        """
        Метод отвечает за обработку пункта меню
        «Вывод всех слов».
        """
        print("Количество слов в словаре:", len(self._anki_game))
        formatted_words = [
            f"{word} - {translation}" for word, translation in self._anki_game
        ]

        print("\n".join(formatted_words))

    def find_translation(self) -> None:
        """
        Метод отвечает за обработку пункта меню
        «Найти перевод слова».
        """
        word = input("Введите слово для поиска перевода: ")
        if word in self._anki_game:
            print(f'Перевод слова "{word}": {self._anki_game.get_translation(word)}')
        else:
            print(f'Слово "{word}" не найдено в словаре.')

    def train_until_time_runs_out(self) -> None:
        """
        Метод отвечает за обработку пункта меню
        «Тренировка на время».
        """
        print("Тренировка на время " f"Чтобы выйти вручную, введите {self.STOP_WORD}")

        try:
            time_limit = float(input("Введите время на тренировку (в секундах): "))
            if time_limit <= 0:
                print("Время должно быть положительным числом.")
                return
        except ValueError:
            print(
                "Некорректный ввод времени. Используется значение по умолчанию 60 секунд."
            )
            time_limit = 60.0

        training_session = self._anki_game.start_time_limited_training(time_limit)

        while training_session.active:
            word = training_session.get_random_word()
            print(f"Ваше слово: {word}")
            user_translation = input("Ваш перевод: ").strip()
            if user_translation.upper() == self.STOP_WORD:
                training_session.end_session()
                break

            is_correct = training_session.check_translation(word, user_translation)

            if is_correct:
                print("Верно!")
            else:
                correct_answer = self._anki_game.get_translation(word)
                print(f"Неправильно, правильный ответ: {correct_answer}")

            if not training_session.active:
                print("Время вышло! Тренировка завершена.")
                break

        user_stat = training_session.get_stat()
        print(
            f"Итоговый счёт: {user_stat['correct_answers']}, "
            f"время игры: {user_stat['total_time']:.3f} секунд"
        )

    def main_loop(self):
        """
        Метод отвечает за отрисовку меню пользовательского
        интерфейса и обработку ввода пользователя.
        """
        self._is_running = True

        while self._is_running:
            menu_choices: list[str] = []
            commands = {}

            for i, (func, description) in enumerate(self.get_available_commands(), 1):
                menu_choices.append(f"{i}. {description}")
                commands[str(i)] = func

            print("Меню:\n" + "\n".join(menu_choices))
            choice = input("Выберите пункт: ")

            if choice in commands:
                commands[choice]()
            else:
                print("Неверный пункт меню")
            print()
