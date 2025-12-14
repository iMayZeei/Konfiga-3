#!/usr/bin/env python3
# Вариант 15. Этап 1: разбор программы и построение промежуточного представления (IR).
#
# Главное изменение по замечанию препода:
#  - IR НЕ сохраняем в JSON, а держим только в памяти (список словарей).

import argparse


# Спецификация варианта 15 (коды операций)
OPCODES = {
    "CONST": 151,       # A = 151, размер 3 байта
    "LOAD": 195,        # A = 195, размер 4 байта
    "STORE": 209,       # A = 209, размер 4 байта
    "BTREVERSE": 163,   # основное имя btreverse()
    "BITREV": 163,      # алиас, как в program.asm
}


# Размеры команд в байтах по таблице варианта 15
SIZES = {
    "CONST": 3,
    "LOAD": 4,
    "STORE": 4,
    "BTREVERSE": 2,
}


def strip_comment(line: str) -> str:
    """Обрезаем комментарий, начинающийся с ';', и лишние пробелы."""
    if ";" in line:
        line = line.split(";", 1)[0]
    return line.strip()


def parse_number(token: str) -> int:
    """Число может быть в виде 10 или 0x10."""
    return int(token, 0)


def parse_line(line: str) -> dict | None:
    """
    Разбор одной строки ASM в словарь IR.
    IR-инструкция – это словарь, например:
      {"mnemonic": "CONST", "A": 151, "B": 152}
    """
    line = strip_comment(line)
    if not line:
        return None

    parts = line.split()
    mnemonic = parts[0].upper()

    if mnemonic == "BITREV":
        mnemonic = "BTREVERSE"

    if mnemonic not in OPCODES:
        raise ValueError(f"Неизвестная команда: {mnemonic}")

    A = OPCODES[mnemonic]

    # Вариант 15 по спецификации:
    #  CONST:   A (0–7) = 151, B (8–20) = константа (13 бит)
    #  LOAD:    A (0–7) = 195, B (8–30) = адрес (23 бита)
    #  STORE:   A (0–7) = 209, B (8–30) = адрес (23 бита)
    #  BTREVERSE: A (0–7) = 163, B (8–15) = смещение/параметр (8 бит)

    if mnemonic == "CONST":
        if len(parts) != 2:
            raise ValueError("Формат: CONST value")
        imm = parse_number(parts[1])
        return {"mnemonic": "CONST", "A": A, "B": imm, "size": SIZES["CONST"]}

    if mnemonic == "LOAD":
        if len(parts) != 2:
            raise ValueError("Формат: LOAD addr")
        addr = parse_number(parts[1])
        return {"mnemonic": "LOAD", "A": A, "B": addr, "size": SIZES["LOAD"]}

    if mnemonic == "STORE":
        if len(parts) != 2:
            raise ValueError("Формат: STORE addr")
        addr = parse_number(parts[1])
        return {"mnemonic": "STORE", "A": A, "B": addr, "size": SIZES["STORE"]}

    if mnemonic == "BTREVERSE":
        if len(parts) != 2:
            raise ValueError("Формат: BTREVERSE value")
        param = parse_number(parts[1])
        return {"mnemonic": "BTREVERSE", "A": A, "B": param, "size": SIZES["BTREVERSE"]}

    raise ValueError(f"Парсер не поддерживает мнемонику: {mnemonic}")


def parse_program(path: str) -> list[dict]:
    """
    Читает ASM-файл и возвращает список словарей IR.
    Это и есть «оставляем промежуточное представление в памяти».
    """
    instructions: list[dict] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            inst = parse_line(line)
            if inst is not None:
                instructions.append(inst)
    return instructions


def main() -> None:
    # Этап 1: CLI-приложение ассемблера, но без JSON-файла.
    parser = argparse.ArgumentParser(
        description="Этап 1 (вариант 15): разбор ASM и вывод IR (без JSON)"
    )
    parser.add_argument("source", help="путь к ASM-файлу (program.asm)")
    parser.add_argument(
        "--test",
        action="store_true",
        help="режим тестирования: вывести A,B (и размер) для каждой команды",
    )
    args = parser.parse_args()

    ir = parse_program(args.source)

    if args.test:
        # Выводим A и B как в спецификации (вместо JSON-файла).
        for inst in ir:
            parts = [f"A={inst['A']}", f"B={inst['B']}"]
            print(", ".join(parts))

        print(f"Всего команд: {len(ir)}")

    # Никакого сохранения IR на диск здесь НЕТ:
    # по требованию препода промежуточное представление остаётся только в памяти.


if __name__ == "__main__":
    main()



