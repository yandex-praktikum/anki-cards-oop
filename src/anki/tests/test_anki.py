from anki.anki import Anki
import pytest


@pytest.mark.parametrize(
    "word, case, expected",
    [
        ("hello", "корректных данных", "hello"),
        (
            "hello world",
            "отсутствия пробельных символов в начале или конце строки",
            "hello world",
        ),
    ],
)
def test_normalize_word_method_returns_valid_input_unchanged(word, case, expected):
    """Метод `normalize_word` класса `Anki` должен вернуть переданную строку
    неизменённой, если:
     - строка записана в нижнем регистре,
     - в начале и в конце строки нет пробелов.
    """
    assert Anki.normalize_word(word) == expected, (
        "Метод `normalize_word` должен возвращать неизменённую строку," f" если {case}"
    )


@pytest.mark.parametrize(
    "word, expected",
    [
        ("pYtHoN", "python"),
        ("Hello World", "hello world"),
        ("   Python   ", "python"),
        ("\tHello World\n", "hello world"),
    ],
)
def test_normalize_word_method_normalizes_word(word, expected):
    """Метод `normalize_word` класса `Anki` должен выполнить нормализацию строки:
    - все символы приведены к нижнему регистру;
    - удалены пробелы в начале и в конце строки.
    """
    assert Anki.normalize_word(word) == expected, (
        "Метод `normalize_word` должен нормализовать"
        " некорректно отформатированные строки."
    )


@pytest.mark.parametrize(
    "invalid_input",
    [
        1,
        [],
        set(),
    ],
)
def test_normalize_word_raises_ValueError_on_invalid_input(invalid_input):
    """Метод `normalize_word` класса `Anki` должен выдавать исключение
    `ValueError`, если в качестве значения параметра `word`
    передана не строка.
    """
    with pytest.raises(ValueError, match="должно быть строкой"):
        Anki.normalize_word(invalid_input)
        pytest.fail(
            "Метод `normalize_word` должен выдавать ValueError"
            " для нестроковых параметров"
        )


def test_anki_init_raises_ValueError_on_invalid_input():
    """
    Конструктор класса `Anki` должен выдавать исключение `ValueError`,
    если в качестве значения параметра `words` передан не словарь.
    """
    with pytest.raises(
        ValueError, match="Значением параметра `words` должен быть словарь"
    ):
        Anki(words=[])
        pytest.fail(
            "Конструктор класса `Anki` должен выбрасывать ValueError, "
            "если параметр `words` не является словарем."
        )


@pytest.mark.parametrize(
    "invalid_word, invalid_translation",
    [
        ("word", 1),
        (1, "слово"),
        (1, []),
    ],
)
def test_anki_add_word_raises_ValueError_on_invalid_input(
    invalid_word, invalid_translation
):
    """
    Метод `add_word` класса `Anki` при передачи в `word` или
    `translation` значений, которые не являются строками,
    должен вызывать ValueError
    """
    with pytest.raises(ValueError, match="Слово должно быть строкой"):
        anki = Anki()
        anki.add_word(word=invalid_word, translation=invalid_translation)
        pytest.fail(
            "Передача в `word` или `translation` значений, которые не являются строками, "
            "вызывает ValueError"
        )
