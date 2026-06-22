from pathlib import Path
import json
import requests
from typing import Callable, Dict, Protocol, TextIO, Type


class LoaderProtocol(Protocol):
    """Протокол для всех загрузчиков."""

    def load_words(self) -> Dict[str, str]: ...
    def save_words(self, words: Dict[str, str]) -> None: ...

    @classmethod
    def from_source(cls: type["LoaderProtocol"], source: str):
        """Создаёт экземпляр загрузчика на основе `source`"""
        loader_cls = loader_registry.get_loader(source)
        return loader_cls.from_source(source)


class LoaderRegistry:
    def __init__(self) -> None:
        self._registry: dict[type[LoaderProtocol], Callable[[str], bool]] = {}

    def register(
        self,
        predicate: Callable[[str], bool],
    ) -> Callable[[type[LoaderProtocol]], type[LoaderProtocol]]:
        def decorator(cls: type[LoaderProtocol]) -> type[LoaderProtocol]:
            self._registry[cls] = predicate
            return cls

        return decorator

    def get_loader(self, source: str) -> type[LoaderProtocol]:
        """Находит подходящий загрузчик для `source`"""
        for loader_cls, predicate in self._registry.items():
            if predicate(source):
                return loader_cls

        raise ValueError(f"Неизвестный источник: {source}")


loader_registry = LoaderRegistry()


class BaseFileLoader:
    DEFAULT_FILE_PATH = "./words.txt"

    def __init__(self, *, file_path=None):
        if file_path is None:
            file_path = self.DEFAULT_FILE_PATH

        self._file_path = Path(file_path)

        if self._file_path.exists() and self._file_path.is_dir():
            raise ValueError(
                f"Путь {file_path} является директорией, а должен быть файлом"
            )

    @classmethod
    def from_source(cls: type["BaseFileLoader"], source: str):
        """Создаёт экземпляр загрузчика из источника."""
        return cls(file_path=source)

    def load_words(self) -> dict[str, str]:
        """Промежуточный метод для загрузки слов из файла."""
        if not self._file_path.exists():
            return {}

        with self._file_path.open("r", encoding="utf-8") as f:
            return self._load_from_file(f)

    def save_words(self, words: Dict[str, str]) -> None:
        """Промежуточный метод для сохранения слов в файл.

        Args:
            words: слова с переводами для сохранения

        """
        if not isinstance(words, dict):
            raise ValueError("Значением параметра `words` должен быть словарь")

        with self._file_path.open("w", encoding="utf-8") as f:
            return self._save_to_file(words, f)

    def _load_from_file(self, file_object) -> Dict[str, str]:
        """Реализует логику загрузки данных определённого формата из `file_object`.

        Метод должен быть переопределён в наследниках

        Parameters
        ----------
        file_object : FileLike
            FileLike объект, из которого идёт чтение данных

        Returns
        -------
        dict
            Словарь с загруженными словами
        """
        raise NotImplementedError

    def _save_to_file(self, words: Dict[str, str], file_object) -> None:
        """Реализует логику сохранения слов в определённом формате в файл `file_object`.

        Метод должен быть переопределён в наследниках

        Parameters
        ----------
        words : dict
            Словарь с словами и переводами
        file_object : FileLike
            FileLike объект, из которого идёт чтение данных

        Returns
        -------
        None
        """
        raise NotImplementedError


@loader_registry.register(lambda s: s.endswith(".txt"))
class TextFileLoader(BaseFileLoader):
    """
    Реализует логику загрузки слов из текстового файла и логику сохранения
    слов в текстовый файл.

    Формат записи: "слово,перевод"
    """

    DEFAULT_FILE_PATH = "./words.txt"

    def _load_from_file(self, file_object: TextIO) -> Dict[str, str]:
        words = {}
        for line in file_object:
            word, translation = line.split(",")
            words[word.strip()] = translation.strip()
        return words

    def _save_to_file(self, words: Dict[str, str], file_object: TextIO) -> None:
        for word, translation in words.items():
            file_object.write(f"{word},{translation}\n")


@loader_registry.register(lambda s: s.endswith(".tsv"))
class TSVFileLoader(BaseFileLoader):
    """
    Реализует логику загрузки слов из TSV  файла и логику сохранения
    слов в TSV файл.

    Формат записи: "слово\tперевод"
    """

    DEFAULT_FILE_PATH = "./words.tsv"

    def _load_from_file(self, file_object: TextIO) -> Dict[str, str]:
        words = {}
        for line in file_object:
            word, translation = line.split("\t")
            words[word.strip()] = translation.strip()
        return words

    def _save_to_file(self, words: Dict[str, str], file_object: TextIO) -> None:
        for word, translation in words.items():
            file_object.write(f"{word}\t{translation}\n")


@loader_registry.register(lambda s: s.endswith(".json"))
class JsonFileLoader(BaseFileLoader):
    """
    Реализует логику загрузки слов из JSON  файла и логику сохранения
    слов в JSON файл.
    """

    DEFAULT_FILE_PATH = "./words.json"

    def _load_from_file(self, file_object: TextIO) -> Dict[str, str]:
        words = json.load(file_object)
        return words

    def _save_to_file(self, words: Dict[str, str], file_object: TextIO) -> None:
        json.dump(words, file_object, indent=2, ensure_ascii=False)


@loader_registry.register(lambda s: s.startswith("http"))
class JsonNetworkLoader:

    def __init__(self, url: str):
        super().__init__()
        self.url = url

    @classmethod
    def from_source(cls: Type["JsonNetworkLoader"], source: str):
        """Создаёт экземпляр загрузчика из URL."""
        return cls(url=source)

    def load_words(self):
        """Загружает слова из сети по указанному URL.

        Returns:
            dict: словарь с загруженными словами
        """

        response = requests.get(self.url)
        words = response.json()
        if isinstance(words, dict):
            return words
        else:
            raise ValueError("Ответ от сервера не является словарем")

    def save_words(self, words: Dict[str, str]) -> None:
        pass
