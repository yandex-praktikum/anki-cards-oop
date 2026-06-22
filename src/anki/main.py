import argparse
import contextlib

from anki.anki import Anki
from anki.ui import TextUI
from anki.loader import loader_registry, LoaderProtocol


def get_loader(source: str) -> LoaderProtocol:
    loader_cls = loader_registry.get_loader(source)
    return loader_cls.from_source(source)


@contextlib.contextmanager
def game_context(loader: LoaderProtocol, anki: Anki):
    """
    Контекстный менеджер для управления жизненным циклом игры.

    Args:
        loader: загрузчик для загрузки и сохранения слов
        anki: экземпляр игры Anki
    """

    try:
        words = loader.load_words()
        if words:
            anki.words = words
    except Exception as e:
        print(f"Предупреждение: не удалось загрузить слова: {e}")

    try:
        yield
    finally:
        try:
            loader.save_words(anki.words)
        except Exception as e:
            print(f"Ошибка при сохранении слов: {e}")


def main():
    parser = argparse.ArgumentParser(prog="anki")

    parser.add_argument(
        "--source",
        default="./words.txt",
        help="Путь до источника со словами или ссылка на загрузку файла",
        metavar="SOURCE_PATH",
    )

    args = parser.parse_args()

    loader = get_loader(args.source)

    anki = Anki()

    with game_context(loader, anki):
        ui = TextUI(anki)
        ui.main_loop()


if __name__ == "__main__":
    main()
