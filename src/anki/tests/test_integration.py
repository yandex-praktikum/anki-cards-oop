import pytest

from anki.anki import Anki
from anki.loader import TextFileLoader


@pytest.fixture()
def tmp_file(tmp_path):
    # Создаём объект пути до файла.
    path = tmp_path / "test_words.txt"
    # Сохраняем в файл слова.
    path.write_text("hello,привет\n", encoding="utf-8")
    # Возвращаем путь до файла из фикстуры.
    return str(path)


def test_integration(tmp_file):
    loader = TextFileLoader(file_path=tmp_file)
    words = loader.load_words()
    anki = Anki(words=words)

    assert anki.words == {"hello": "привет"}

    anki.add_word(word="cat", translation="кошка")
    loader.save_words(anki.words)

    with open(tmp_file, "r", encoding="utf-8") as file:
        content = file.read().strip().split("\n")
        assert content == ["hello,привет", "cat,кошка"]
