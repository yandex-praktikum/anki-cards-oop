import pytest
from anki.loader import TextFileLoader


@pytest.fixture()
def tmp_file(tmp_path):
    # Создаём объект пути до файла.
    path = tmp_path / "test_words.txt"
    # Сохраняем в файл слова.
    path.write_text("hello,привет\n", encoding="utf-8")
    # Возвращаем путь до файла из фикстуры.
    return str(path)


def test_load_words_loads_words_from_comma_separated_values(tmp_file):
    """Метод `load_words` класса `TextFileLoader` должен выполнить
    загрузку слов из файла, путь до которого передан
    при инициализации экземпляра класса `TextFileLoader`.
    """
    loader = TextFileLoader(file_path=tmp_file)
    words = loader.load_words()
    assert words == {"hello": "привет"}


@pytest.fixture()
def tmp_file_to_save(tmp_path):
    # Создаём объект пути до файла.
    path = tmp_path / "test_words_to_save.txt"
    # Возвращаем путь до файла из фикстуры.
    return str(path)


def test_save_words_saves_words_as_comma_separated_values(tmp_file_to_save):
    """
    Метод `save_words` класса `TextFileLoader` должен сохранять
    слова в файл в формате «слово,перевод»
    """
    loader = TextFileLoader(file_path=tmp_file_to_save)
    words_to_save = {"hello": "привет"}
    loader.save_words(words=words_to_save)
    with open(tmp_file_to_save, "r", encoding="utf-8") as file:
        content = file.read().strip()
        assert content == "hello,привет"
