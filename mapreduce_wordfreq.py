''' MapReduce аналіз частоти слів + візуалізація '''

'''
Напишіть Python-скрипт, який завантажує текст із заданої URL-адреси, аналізує частоту використання слів 
у тексті за допомогою парадигми MapReduce і візуалізує топ-слова з найвищою частотою використання у тексті.

Покрокова інструкція

Імпортуйте необхідні модулі (matplotlib та інші).
Візьміть код реалізації MapReduce з конспекту.
Створіть функцію visualize_top_words для візуалізації результатів.
У головному блоці коду отримайте текст за URL, застосуйте MapReduce та візуалізуйте результати.
'''

import string
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import defaultdict, Counter
import matplotlib.pyplot as plt
import requests

# 1. Функція для завантаження тексту з URL

def get_text(url):
    try:
        # Використовуємо requests для отримання тексту з інтернету
        response = requests.get(url)
        response.raise_for_status()  # Перевірка на помилки HTTP
        return response.text
    except requests.RequestException as e:
        print(f"Помилка завантаження тексту: {e}")
        return ""  # Якщо помилка, повертаємо порожній рядок

# 2. Функція для видалення знаків пунктуації

def remove_punctuation(text):
    return text.translate(str.maketrans("", "", string.punctuation)) # str.maketrans створює таблицю перекладу символів

# 3. Функція map для MapReduce

def map_function(word):
    # Для кожного слова повертаємо пару (слово, 1)
    return word.lower(), 1 # .lower() приводить слово до нижнього регістру

# 4. Функція shuffle для групування значень по ключу

def shuffle_function(mapped_values):
    shuffled = defaultdict(list)  # створюємо словник, де ключі – слова, значення – список одиниць
    for key, value in mapped_values:
        shuffled[key].append(value)  # додаємо 1 для кожного слова
    return shuffled.items()  # повертаємо елементи словника 

# 5. Функція reduce для підрахунку частоти

def reduce_function(key_values):
    key, values = key_values
    return key, sum(values)  # підсумовуємо всі 1 для одного слова

# 6. Основна функція MapReduce

def map_reduce(text, num_threads=8, search_words=None):
    text = remove_punctuation(text)  # видаляємо пунктуацію
    words = text.split()  # розбиваємо текст на слова

    # Якщо передано список пошукових слів, залишаємо лише їх
    if search_words:
        words = [word for word in words if word in search_words]

    # Виконуємо паралельний маппінг використавши ThreadPoolExecutor()

    mapped_values = []
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        # Створюємо задачі для кожного слова
        futures = [executor.submit(map_function, word) for word in words]
        # Чекаємо на завершення всіх потоків і збираємо результати
        for fut in as_completed(futures):
            mapped_values.append(fut.result())

    # Shuffle – групування результатів по словах

    shuffled_values = shuffle_function(mapped_values)

    # Reduce – підрахунок загальної частоти

    reduced_values = [reduce_function(kv) for kv in shuffled_values]

    return dict(reduced_values)  # повертаємо словник {слово: кількість}

# 7. Функція для візуалізації топ-10 слів

def visualize_top_words(result, top_n=10):
    top_words = Counter(result).most_common(top_n)  # отримуємо топ-10 найчастіше вживаних слів
    if not top_words:
        print("Немає слів для візуалізації")
        return
    words, counts = zip(*top_words)  # розділяємо на окремі списки слів та кількостей

    # Створюємо графік
    plt.figure(figsize=(10, 6))
    plt.barh(words, counts, color='skyblue')
    plt.xlabel('Frequency')
    plt.ylabel('Words')
    plt.title(f'Top {top_n} Most Frequent Words')
    plt.gca().invert_yaxis()  # перевертаємо графік, щоб найбільші значення були зверху
    plt.show()

# 8. Виконання
if __name__ == '__main__':
    # Вказуємо URL тексту для аналізу
    url = "https://gutenberg.net.au/ebooks01/0100021.txt"
    text = get_text(url)  # завантажуємо текст
    if text:
        # Виконуємо MapReduce з 8 потоками
        result = map_reduce(text, num_threads=8)
        # Візуалізуємо топ-10 слів
        visualize_top_words(result, top_n=10)