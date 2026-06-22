from typing import Dict, Iterator, Tuple, Union
from random import choice
import time


class TrainingSession:
    """Базовый класс для тренировочных сессий."""

    def __init__(self, anki: "Anki") -> None:
        self.active: bool = True

        self._anki: "Anki" = anki
        self._start_time: float = time.time()
        self._end_time: float = self._start_time
        self._user_score: int = 0
        self._last_word: Union[str, None] = None
        self._word_checked: bool = True

    def get_random_word(self) -> str:
        """
        Возвращает случайное слово из словаря Anki и
        сохраняет его как последнее выданное слово.

        Returns:
            str: случайное слово из словаря Anki
        """
        if self.active:
            word = self._anki.get_random_word()
            self._last_word = word
            self._word_checked = False
        else:
            ValueError("Нельзя получить слово, если сессия завершена.")

        return word

    def check_translation(self, word: str, translation: str) -> bool:
        """
        Проверяет правильность перевода слова.

        Args:
            word: слово для перевода
            translation: перевод пользователя

        Returns:
            bool: True, если перевод верен, и False в противном случае
        """
        if not self.active:
            raise ValueError("Нельзя проверять перевод, если сессия завершена.")

        if self._word_checked:
            raise ValueError("Нельзя проверить перевод слова повторно.")

        is_correct = self._anki.check_translation(word, translation)
        self._word_checked = True

        return is_correct

    def end_session(self):
        """
        Завершает тренировочную сессию, фиксирует время окончания и
        сохраняет статистику.
        """
        if self.active:
            self.active = False
            self._end_time = time.time()
            return self._anki.end_session()
        else:
            raise ValueError("Сессия уже завершена.")

    def get_stat(self) -> Dict[str, Union[int, float]]:
        """
        Возвращает статистику текущей сессии,
        включая количество правильных ответов и общее время.

        Returns:
            dict: словарь с ключами "correct_answers" и "total_time"
        """
        if self.active:
            total_time = time.time() - self._start_time
        else:
            total_time = self._end_time - self._start_time

        return {"correct_answers": self._user_score, "total_time": total_time}


class ZeroMistakesTraining(TrainingSession):
    """Класс для тренировки до первой ошибки."""

    def check_translation(self, word: str, translation: str) -> bool:
        is_correct = super().check_translation(word, translation)

        if is_correct:
            self._user_score += 1
        else:
            self.end_session()

        return is_correct


class TimeLimitedTraining(TrainingSession):
    """Класс для тренировки на время."""

    def __init__(self, anki: "Anki", time_limit: float = 60.0):
        super().__init__(anki)
        self._time_limit: float = time_limit

    def check_translation(self, word, translation):
        is_correct = super().check_translation(word, translation)

        if is_correct:
            self._user_score += 1

        spent_time = time.time() - self._start_time
        if spent_time > self._time_limit:
            self.end_session()

        return is_correct


class Anki:
    """Класс для основной логики игры."""

    def __init__(self, *, words: Union[dict[str, str], None] = None) -> None:
        words = words if words is not None else {}

        if not isinstance(words, dict):
            raise ValueError("Значением параметра `words` должен быть словарь")

        self._words: dict[str, str] = self._normalize_dict(words)

        self._session_active: bool = False

    @property
    def words(self) -> Dict[str, str]:
        """
        Геттер для получения копии словаря слов.

        Returns:
            Dict[str, str]: копия словаря слов
        """
        return {**self._words}

    @words.setter
    def words(self, value: Union[dict[str, str], None]) -> None:
        """
        Сеттер для установки словаря слов.
        """
        if self._session_active:
            raise ValueError(
                "Не разрешено полностью менять слова во время активной тренировки."
            )
        if not isinstance(value, dict):
            raise ValueError("Значением параметра `words` должен быть словарь")

        self._words = self._normalize_dict(value)

    def _normalize_dict(self, words: Dict[str, str]) -> Dict[str, str]:
        """
        Приводит все слова и переводы в словаре к нормализованному виду

        Returns:
            Dict[str, str]: нормализованный словарь слов
        """
        normalized_words = {}
        for key, value in words.items():
            normalized_words[self.normalize_word(key)] = self.normalize_word(value)

        return normalized_words

    @staticmethod
    def normalize_word(word: str) -> str:
        """
        Приводит слово к нормализованному виду:
        удаляет лишние пробелы и приводит к нижнему регистру.

        Args:
            word: слово для нормализации

        Returns:
            str: нормализованное слово
        """
        if not isinstance(word, str):
            raise ValueError("Слово должно быть строкой")
        return word.lower().strip()

    def add_word(self, word: str, translation: str) -> None:
        """
        Добавляет нормализованное слово и его перевод в игру.

        Args:
            word: слово для перевода
            translation: перевод слова

        Returns:
            None
        """
        normalized_word = self.normalize_word(word)
        normalized_translation = self.normalize_word(translation)
        if normalized_word and normalized_translation:
            self._words[normalized_word] = normalized_translation

    def __contains__(self, word: str) -> bool:
        """
        Проверяет, содержится ли слово в словаре.

        Args:
            word: слово для проверки

        Returns:
            bool: True, если слово есть в словаре, иначе False
        """
        normalized_word = self.normalize_word(word)
        return normalized_word in self._words

    def __str__(self) -> str:
        """
        Возвращает строковое представление объекта Anki.

        Returns:
            str: строка с информацией о количестве слов
        """
        return f"Колода карт Anki, total_words: {len(self._words)}"

    def get_random_word(self) -> str:
        """Возращает случайно слово из словаря.

        Returns:
          str: случайное слово из словаря
        """
        if not self._words:
            raise ValueError("Словарь пуст. Нет слов для выбора")
        self._last_word = choice(list(self._words.keys()))

        return self._last_word

    def check_translation(self, word: str, translation: str) -> bool:
        """
        Проверяет правильность перевода пользователя.

        Args:
          word: слово для перевода
          translation: перевод пользователя

        Returns:
          bool: True, если перевод верен,
          и False в противном случае
        """
        if self._session_active:
            if word != self._last_word:
                raise ValueError("Работаем только с последним выданным словом.")

        normalized_word = self.normalize_word(word)
        normalized_translation = self.normalize_word(translation)

        correct_translation = self.get_translation(normalized_word)

        return normalized_translation == correct_translation

    def get_translation(self, word: str) -> str:
        """
        Возвращает перевод слова, переданного в аргументе word.

        Args:
          word: слово для перевода

        Returns:
          str: перевод
        """

        normalized_word = self.normalize_word(word)

        if normalized_word not in self._words:
            raise ValueError(f"Слово {normalized_word} отсутствует в словаре.")

        return self._words[normalized_word]

    def __iter__(self) -> Iterator[Tuple[str, str]]:
        """
        Превращает класс в итерируемый объект.
        """
        return iter(self._words.items())

    def __len__(self) -> int:
        """
        Возвращает количество слов в словаре.

        Returns:
            int: количество слов
        """
        return len(self._words)

    def start_session(self) -> None:
        """Начинает новую тренировочную сессию."""
        if self._session_active:
            raise RuntimeError("Нельзя начать тренировку, если она уже начата")

        self._session_active = True

    def start_zero_mistakes_training(self) -> TrainingSession:
        if self._session_active:
            raise RuntimeError("Нельзя начать тренировку, если она уже начата")
        self._session_active = True

        return ZeroMistakesTraining(self)

    def start_time_limited_training(self, time_limit: float = 60.0) -> TrainingSession:
        if self._session_active:
            raise RuntimeError("Нельзя начать тренировку, если она уже начата")
        self._session_active = True

        return TimeLimitedTraining(self, time_limit)

    def end_session(self) -> None:
        if not self._session_active:
            raise RuntimeError("Нельзя завершить неактивную сессию тренировки")
        self._session_active = False
