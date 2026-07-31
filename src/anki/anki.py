class Anki:
    def __init__(self, *, words=None):
        if words is None:
            words = {}
        self.words = words
        if not isinstance(words, dict):
            raise ValueError('Значение параметра `words` должно быть словарём')
        for key in words.keys():
            if not isinstance(key, str) or not isinstance(words[key], str):
                raise ValueError(
                    'Значение параметра `words` должно быть строкой')
