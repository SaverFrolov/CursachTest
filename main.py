import os
import matplotlib.pyplot as plt
from collections import Counter
from datetime import datetime


ADMIN_PASSWORD = "admin123"

QUESTIONS_FILE = "quest.txt"
RESULTS_FILE = "rez.txt"


def load_questions():
    questions = []

    with open(QUESTIONS_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                parts = line.split('|')
                if len(parts) >= 3:
                    question = {
                        'number': parts[0],
                        'text': parts[1],
                        'type': parts[2],
                        'options': parts[3].split(',') if len(parts) > 3 and parts[3] else []
                    }
                    questions.append(question)
    return questions


def save_result(results):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(RESULTS_FILE, 'a', encoding='utf-8') as f:
        f.write(f"\n--- Опрос от {timestamp} ---\n")
        for result in results:
            f.write(f"{result}\n")


def ask_question(question):
    print(f"Вопрос {question['number']}: {question['text']}")

    q_type = question['type']

    if q_type == 'множественный выбор':
        for i, option in enumerate(question['options'], 1):
            print(f"{i}. {option}")
        while True:
            choice = int(input("\nВаш выбор (введите номер): "))
            if 1 <= choice <= len(question['options']):
                answer = question['options'][choice - 1]
                return f"Вопрос {question['number']}: {answer}"
            else:
                print(f"Пожалуйста, введите число от 1 до {len(question['options'])}")
    elif q_type == 'оценка':
        while True:
            rating = int(input("Введите оценку от 1 до 10: "))
            if 1 <= rating <= 10:
                return f"Вопрос {question['number']}: {rating}"
            else:
                print("Оценка должна быть от 1 до 10")

    elif q_type == 'да или нет':
        print("1. Да")
        print("2. Нет")
        while True:
            try:
                choice = int(input("\nВаш выбор (1 или 2): "))
                if choice == 1:
                    return f"Вопрос {question['number']}: Да"
                elif choice == 2:
                    return f"Вопрос {question['number']}: Нет"
                else:
                    print("Пожалуйста, введите 1 или 2")
            except ValueError:
                print("Пожалуйста, введите корректное число")

    elif q_type == 'ввод с консоли':
        answer = input("Ваш ответ: ").strip()
        return f"Вопрос {question['number']}: {answer}"


def user_mode():
    print("РЕЖИМ ПОЛЬЗОВАТЕЛЯ - ПРОХОЖДЕНИЕ ОПРОСА")
    print("Добро пожаловать! Пожалуйста, ответьте на следующие вопросы.")
    print("Опрос полностью анонимный.\n")

    questions = load_questions()
    if not questions:
        print("Нет доступных вопросов для опроса.")
        return

    results = []
    for question in questions:
        answer = ask_question(question)
        results.append(answer)

    save_result(results)
    print("Спасибо за участие в опросе! Ваши ответы сохранены.")


def view_results():

    print("РЕЗУЛЬТАТЫ ОПРОСОВ")

    with open(RESULTS_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
        if content.strip():
            print(content)
        else:
            print("Результаты пока отсутствуют.")


def parse_results():

    results_by_question = {}

    with open(RESULTS_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line.startswith('Вопрос'):
                parts = line.split(': ', 1)
                if len(parts) == 2:
                    q_num = parts[0].replace('Вопрос ', '')
                    answer = parts[1]
                    if q_num not in results_by_question:
                        results_by_question[q_num] = []
                    results_by_question[q_num].append(answer)

    return results_by_question


def build_chart():
    questions = load_questions()
    if not questions:
        print("\nНет вопросов для построения графиков.")
        return

    results = parse_results()
    if not results:
        print("\nНет результатов для построения графиков.")
        return

    print("ПОСТРОЕНИЕ ГРАФИКОВ")
    print("Доступные вопросы:")

    for q in questions:
        count = len(results.get(q['number'], []))
        print(f"{q['number']}. {q['text']} (Ответов: {count})")

    q_num = input("\nВведите номер вопроса для построения графика: ").strip()

    question = next((q for q in questions if q['number'] == q_num), None)
    if not question:
        print("Вопрос не найден.")
        return

    if q_num not in results:
        print("Нет ответов на этот вопрос.")
        return

    answers = results[q_num]
    q_type = question['type']

    plt.figure(figsize=(10, 6))

    if q_type == 'множественный выбор':
        answer_counts = Counter(answers)
        options = list(answer_counts.keys())
        counts = list(answer_counts.values())

        plt.bar(options, counts, color='skyblue', edgecolor='black')
        plt.xlabel('Варианты ответов', fontsize=12)
        plt.ylabel('Количество ответов', fontsize=12)
        plt.title(f'Вопрос {q_num}: {question["text"]}', fontsize=14, wrap=True)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

    elif q_type == 'оценка':
        ratings = [int(a) for a in answers]
        x_values = list(range(1, len(ratings) + 1))

        plt.plot(x_values, ratings, marker='o', color='green', linewidth=2, markersize=8)
        plt.xlabel('Номер ответа', fontsize=12)
        plt.ylabel('Оценка', fontsize=12)
        plt.title(f'Вопрос {q_num}: {question["text"]}', fontsize=14)
        plt.ylim(0, 11)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

    elif q_type == 'да или нет':
        answer_counts = Counter(answers)
        labels = list(answer_counts.keys())
        sizes = list(answer_counts.values())
        colors = ['#66b3ff', '#ff9999']

        plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
                startangle=90, textprops={'fontsize': 12})
        plt.title(f'Вопрос {q_num}: {question["text"]}', fontsize=14)
        plt.axis('equal')

    elif q_type == 'ввод с консоли':
        print(f"\nТекстовые ответы на вопрос {q_num}:")
        for i, answer in enumerate(answers, 1):
            print(f"{i}. {answer}")
        print("\nДля текстовых вопросов график не строится.")
        return

    plt.show()
    print("\nГрафик построен успешно!")


def add_question():
    print("ДОБАВЛЕНИЕ НОВОГО ВОПРОСА")

    questions = load_questions()
    next_number = str(len(questions) + 1)

    print(f"\nНомер вопроса: {next_number}")
    text = input("Введите текст вопроса: ").strip()

    print("\nТипы вопросов:")
    print("1. множественный выбор")
    print("2. оценка")
    print("3. да или нет")
    print("4. ввод с консоли")

    type_choice = input("\nВыберите тип вопроса (1-4): ").strip()

    type_map = {
        '1': 'множественный выбор',
        '2': 'оценка',
        '3': 'да или нет',
        '4': 'ввод с консоли'
    }

    q_type = type_map.get(type_choice)
    if not q_type:
        print("Некорректный выбор типа вопроса.")
        return

    options = ""
    if q_type == 'множественный выбор':
        print("\nВведите варианты ответов через запятую:")
        options = input().strip()

    new_question = f"{next_number}|{text}|{q_type}|{options}\n"

    with open(QUESTIONS_FILE, 'a', encoding='utf-8') as f:
        f.write(new_question)

    print("\nВопрос успешно добавлен!")


def view_swot_answers():
    questions = load_questions()
    results = parse_results()

    print("ТЕКСТОВЫЕ ОТВЕТЫ (SWOT-АНАЛИЗ)")

    text_questions = [q for q in questions if q['type'] == 'ввод с консоли']

    if not text_questions:
        print("\nНет вопросов с текстовым вводом.")
        return

    for q in text_questions:
        if q['number'] in results:
            print(f"\nВопрос {q['number']}: {q['text']}")
            for i, answer in enumerate(results[q['number']], 1):
                print(f"{i}. {answer}")
        else:
            print(f"\nВопрос {q['number']}: {q['text']}")
            print("Ответов пока нет.")


def admin_mode():
    print("ВХОД В РЕЖИМ АДМИНИСТРАТОРА")

    password = input("Введите пароль: ")
    if password != ADMIN_PASSWORD:
        print("\nНеверный пароль!")
        return

    print("\nДоступ разрешен!")

    while True:
        print("ПАНЕЛЬ АДМИНИСТРАТОРА")
        print("1. Просмотреть результаты опросов")
        print("2. Построить график по вопросу")
        print("3. Добавить новый вопрос")
        print("4. Просмотреть текстовые ответы (SWOT)")
        print("5. Показать все вопросы")
        print("0. Выход из режима администратора")

        choice = input("\nВыберите действие: ").strip()

        if choice == '1':
            view_results()
        elif choice == '2':
            build_chart()
        elif choice == '3':
            add_question()
        elif choice == '4':
            view_swot_answers()
        elif choice == '5':
            show_all_questions()
        elif choice == '0':
            print("\nВыход из режима администратора.")
            break
        else:
            print("\nНекорректный выбор. Попробуйте снова.")


def show_all_questions():
    questions = load_questions()

    print("ВСЕ ВОПРОСЫ ОПРОСА")

    if not questions:
        print("\nВопросы отсутствуют.")
        return

    for q in questions:
        print(f"\nВопрос {q['number']}: {q['text']}")
        print(f"Тип: {q['type']}")
        if q['options']:
            print(f"Варианты: {', '.join(q['options'])}")


def main():
    print("СИСТЕМА АВТОМАТИЗИРОВАННОГО ОПРОСА")

    while True:
        print("ГЛАВНОЕ МЕНЮ")
        print("1. Пройти опрос (режим пользователя)")
        print("2. Войти как администратор")
        print("0. Выход из программы")

        choice = input("\nВыберите режим: ").strip()

        if choice == '1':
            user_mode()
        elif choice == '2':
            admin_mode()
        elif choice == '0':
            print("Спасибо за использование программы!")
            break
        else:
            print("\nНекорректный выбор. Попробуйте снова.")

main()