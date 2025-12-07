#!/usr/bin/env python3
# Вариант 15. Этап 1: ассемблер -> промежуточное представление (IR)

import argparse
import json

# Этап 1, пункт 2:
# Описание мнемоник и кодов операций (поле A) по спецификации варианта 15.
OPCODES = {
    "CONST": 151,   # загрузка константы
    "LOAD": 195,    # чтение значения из памяти
    "STORE": 209,   # запись значения в память
    "BITREV": 163,  # унарная операция bitreverse()
}

# Размеры команд в байтах (из таблиц задания)
SIZES = {
    "CONST": 3,
    "LOAD": 4,
    "STORE": 4,
    "BITREV": 2,
}


def strip_comment(line: str) -> str:
    # Этап 1, пункт 2:
    # Поддержка комментариев в языке ассемблера (начинаются с ';').
    if ";" in line:
        line = line.split(";", 1)[0]
    return line.strip()


def parse_line(line: str):
    """
    Этап 1, пункт 2 и 4:
    Разбор одной строки человеческо-читаемого языка ассемблера
    в промежуточное представление (словарь с полями A, B, size и mnemonic).

    Принятый синтаксис (упрощённый "алгебраический"):
        CONST 123       ; константа в аккумулятор
        LOAD  100       ; чтение из памяти по адресу 100
        STORE 200       ; запись аккумулятора в память по адресу 200
        BITREV 3        ; bitreverse( MEM[ACC + 3] )
    """
    line = strip_comment(line)
    if not line:
        return None

    parts = line.split()
    mnemonic = parts[0].upper()

    if mnemonic not in OPCODES:
        raise ValueError(f"Неизвестная команда: {mnemonic}")

    # Каждая команда в нашем синтаксисе имеет ровно один числовой аргумент.
    if len(parts) != 2:
        raise ValueError(f"{mnemonic}: ожидается один аргумент (константа/адрес/смещение)")

    # Можно писать числа как 10, 0x10 и т.п. благодаря int(..., 0)
    value = int(parts[1], 0)

    inst = {
        "mnemonic": mnemonic,
        "A": OPCODES[mnemonic],
        "B": value,
        "size": SIZES[mnemonic],
    }
    return inst


def main():
    # Этап 1, пункт 1:
    # Ассемблер принимает на вход аргументы командной строки:
    #   - путь к исходному файлу с текстом программы
    #   - путь к файлу результата (IR в JSON)
    #   - режим тестирования (--test)
    parser = argparse.ArgumentParser(
        description="Вариант 15. Этап 1: ассемблер -> IR"
    )
    parser.add_argument("source", help="исходный .asm файл")
    parser.add_argument("ir_output", help="выходной JSON-файл с промежуточным представлением")
    parser.add_argument(
        "--test",
        action="store_true",
        help="вывести A,B для каждой команды для сверки со спецификацией УВМ",
    )
    args = parser.parse_args()

    # Этап 1, пункт 4:
    # Формируем внутреннее представление (список словарей с A,B,size,mnemonic).
    instructions = []
    with open(args.source, "r", encoding="utf-8") as f:
        for line in f:
            inst = parse_line(line)
            if inst:
                instructions.append(inst)

    # Сохраняем IR в JSON-файл.
    with open(args.ir_output, "w", encoding="utf-8") as f:
        json.dump(instructions, f, ensure_ascii=False, indent=2)

    # Этап 1, пункт 5:
    # В режиме тестирования выводим промежуточное представление в формате полей A,B.
    if args.test:
        for inst in instructions:
            print(f"A={inst['A']}, B={inst['B']}")


if __name__ == "__main__":
    main()

