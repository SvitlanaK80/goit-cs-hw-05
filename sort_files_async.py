'''
Напишіть Python-скрипт, який буде читати всі файли у вказаній користувачем вихідній папці (source folder) 
і розподіляти їх по підпапках у директорії призначення (output folder) на основі розширення файлів. 
Скрипт повинен виконувати сортування асинхронно для більш ефективної обробки великої кількості файлів.

Покрокова інструкція

Імпортуйте необхідні асинхронні бібліотеки.
Створіть об'єкт ArgumentParser для обробки аргументів командного рядка.
Додайте необхідні аргументи для визначення вихідної та цільової папок.
Ініціалізуйте асинхронні шляхи для вихідної та цільової папок.
Напишіть асинхронну функцію read_folder, яка рекурсивно читає всі файли у вихідній папці та її підпапках.
Напишіть асинхронну функцію copy_file, яка копіює кожен файл у відповідну підпапку у цільовій папці на основі його розширення.
Налаштуйте логування помилок.
Запустіть асинхронну функцію read_folder у головному блоці.
'''

import argparse
import asyncio
import logging
from aiopath import AsyncPath
from aioshutil import copyfile

# Асинхронна функція для рекурсивного обходу папки
async def read_folder(path: AsyncPath) -> None:
    async for item in path.iterdir():  # перебираємо всі елементи папки
        if await item.is_dir():  # якщо це підпапка
            await read_folder(item)  # рекурсивно заходимо в неї
        else:
            await copy_file(item)  # якщо файл — копіюємо

# Асинхронна функція копіювання файлів за розширенням
async def copy_file(file: AsyncPath) -> None:
    try:
        extension_name = file.suffix[1:] or "no_extension"  # без крапки
        extension_folder = output / extension_name
        await extension_folder.mkdir(exist_ok=True, parents=True)  # створюємо підпапку
        await copyfile(file, extension_folder / file.name)  # копіюємо файл
        logging.info(f"Copied: {file} -> {extension_folder}")
    except Exception as e:
        logging.error(f"Error copying {file}: {e}")

if __name__ == "__main__":
    # Налаштування логування
    logging.basicConfig(level=logging.INFO, format="%(threadName)s %(message)s")

    # Налаштування аргументів командного рядка
    parser = argparse.ArgumentParser(description="Async file sorter by extension")
    parser.add_argument("source", type=str, help="Source folder path")
    parser.add_argument("output", type=str, help="Output folder path")
    args = parser.parse_args()

    # Шляхи
    source = AsyncPath(args.get("source"))
    output = AsyncPath(args.get("output"))

    # Запуск асинхронного сортування
    asyncio.run(read_folder(source))