import random
import time
import sys

STOP_WORD = 'СТОП'


def load_words(filename='words.txt'):
    """
    Выгружает все слова из файла и форматирует их в словарь words
    """
    try:
        with open(filename, 'r', encoding='UTF-8') as file:
            lines = []
            for line in file:
                if (',' in line and line.count(',') == 1):
                    line = line.strip()
                    line = line.split(',')
                    lines.append(line)
            words = {line[0]: line[1] for line in lines}
            return words
    except FileNotFoundError:
        print(f'Файл {filename} не найден')
        sys.exit(1)


def print_statistics(score, total_time):
    """
    Выводит пользователю итоговую статистику игры
    """
    print(f'Ваш итоговый счет: {score}')
    if score > 0:
        avg_game_time = total_time / score
        print(f'Время игры: {total_time:.2f} секунд '
              f'(среднее время: {avg_game_time:.2f} сек.)')
    else:
        print(f'Время игры: {total_time:.2f} секунд '
              f'(среднее время: —)')


def ask_and_check(word, correct):
    """
    Выводит пользователю вопрос со словом и ждет
    ответ от пользователя,
    следом проверяет его с корректным вариантом
    перевода и возвращает кортеж значений
    """
    print(f'Ваше слово: {word}')
    start_time = time.monotonic()
    user_input = input('Ваш перевод: ')
    end_time = time.monotonic()
    total_time = round(end_time - start_time, 2)
    user_input = user_input.strip()
    if user_input.lower() == STOP_WORD.lower():
        return (True, False, 0.0)
    is_correct = user_input.lower() == correct.strip().lower()
    return (False, is_correct, total_time)


def start_game(words):
    """
    Запускает бесконечный режим игры, где пользователь
    называет перевод случайно выбранных слов из словаря
    """
    if not words:
        print('ваш словарь пуст')
        return
    print('Чтобы закончить, введите СТОП')
    score = 0
    game_time = 0
    while True:
        random_word = random.choice(list(words.keys()))
        random_word_translate = words[random_word]
        is_exit, is_correct, answer_time = ask_and_check(
            random_word, random_word_translate)
        game_time += answer_time
        if is_exit:
            print('Спасибо за игру!')
            print_statistics(score, game_time)
            return
        if is_correct:
            print(f'Верно! Время на ответ: {answer_time} секунд')
            score += 1
        else:
            print(f'Неправильно, правильный ответ: {random_word_translate}'
                  f' (Время на ответ: {answer_time} секунд)')


def train_until_mistake(words):
    """
    Режим игры до первой ошибки: пользователь переводит
    случайно выбранные
    слова из словаря до тех пор,
    пока не ошибётся либо не введёт слово «стоп».
    """
    if not words:
        print('ваш словарь пуст')
        return
    print('Режим: игра до первой ошибки!'
          ' Чтобы выйти вручную, введите СТОП')
    score = 0
    game_time = 0
    while True:
        random_word = random.choice(list(words.keys()))
        random_word_translate = words[random_word]
        is_exit, is_correct, answer_time = ask_and_check(
            random_word, random_word_translate)
        game_time += answer_time
        if is_exit:
            print('Выход из режима по запросу пользователя.')
            print_statistics(score, game_time)
            return
        if is_correct:
            score += 1
            print(f'Верно! Всего очков: {score}'
                  f' (ответ за {answer_time} секунд)')
        else:
            print(f'Ошибка! Неверно. Правильный ответ:'
                  f' {random_word_translate}')
            print_statistics(score, game_time)
            return


def add_words(words):
    """
    Добавляет новые слова в словарь
    до тех пор, пока пользователь не введет слово стоп
    в словарь добавляются только полные
    значения формата «слово — перевод», неполные значения
    в словарь не попадают
    """
    print('Чтобы закончить, введите СТОП')
    while True:
        word_input = input('Введите слово: ').strip()
        if word_input.lower() == STOP_WORD.lower():
            return
        translate_input = input('Введите перевод: ').strip()
        if translate_input.lower() == STOP_WORD.lower():
            return
        if not word_input or not translate_input:
            continue
        words[word_input] = translate_input


def show_all_words(words):
    """
    Функция для вывода в консоль
    содержимого актуального словаря со словами
    """
    print('; '.join(f'{word} - {translate}'
                    for word, translate in words.items()))


def save_words(words, filename='words.txt'):
    """
    Функция для обновления содержимого файла
    со словарем либо для создания нового файла
    со словарем
    """
    with open(filename, 'w', encoding='UTF-8') as file:
        count = 0
        for word in words:
            count += 1
            file.write(f'{word},{words[word]}\n')
        print(f'«Было сохранено {count} слов в файл {filename}»')


def main():
    """
    Функция точка входа для всей программы выводит меню для пользователя,
    при выборе любого из элементов меню запускает нужную функцию
    """
    words = load_words()
    print(f'Было загружено {len(words)} слов из файла words.txt')
    while True:
        menu = '''Меню:
        1. Начать игру
        2. Добавить слова
        3. Тренировка до первой ошибки
        4. Вывод всех слов
        5. Выход
        '''
        print(menu)
        menu_choice = input('Пункт меню: ').strip()
        if menu_choice == '1':
            start_game(words)
        elif menu_choice == '2':
            add_words(words)
        elif menu_choice == '3':
            train_until_mistake(words)
        elif menu_choice == '4':
            show_all_words(words)
        elif menu_choice == '5':
            save_words(words)
            sys.exit()
        else:
            print('Неизвестный пункт меню')


if __name__ == '__main__':
    main()
