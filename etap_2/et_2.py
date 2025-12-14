#!/usr/bin/env python3
# Вариант 15. Этап 2: формирование машинного кода.
#
# Главное по замечаниям препода:
#  1) Не читаем IR из JSON – снова сами разбираем ASM в IR (список словарей)
#     с помощью функций из et_1.py. IR существует только в памяти.
#  2) Для каждого поля используем МАСКУ и логическое И (&) по спецификации.

import argparse
from pathlib import Path

# Импортируем разбор ASM и построение IR из Этапа 1
from et_1 import parse_program


def encode_instruction(inst: dict) -> bytes:
    """
    Кодируем одну IR-инструкцию в байты по варианту 15.
    Используем маски (&) для ограничения полей по ширине.
    """
    mnemonic = inst["mnemonic"]
    A = inst["A"]
    B = inst["B"]

    # A всегда 8 бит (0–7)
    A_masked = A & 0xFF

    if mnemonic == "CONST":
        # CONST: A (0–7), B (8–20, 13 бит), всего 3 байта (24 бита)
        # Маска для B: 13 бит => 0x1FFF
        B_masked = B & 0x1FFF
        value = A_masked | (B_masked << 8)
        return value.to_bytes(3, "little")

    if mnemonic == "LOAD":
        # LOAD: A (0–7), B (8–30, 23 бита), всего 4 байта (32 бита)
        # Маска для B: 23 бита => 0x7FFFFF
        B_masked = B & 0x7FFFFF
        value = A_masked | (B_masked << 8)
        return value.to_bytes(4, "little")

    if mnemonic == "STORE":
        # STORE: A (0–7), B (8–30, 23 бита), всего 4 байта (32 бита)
        B_masked = B & 0x7FFFFF
        value = A_masked | (B_masked << 8)
        return value.to_bytes(4, "little")

    if mnemonic == "BTREVERSE":
        # BTREVERSE: A (0–7), B (8–15, 8 бит), всего 2 байта (16 бит)
        # Маска для B: 8 бит => 0xFF
        B_masked = B & 0xFF
        value = A_masked | (B_masked << 8)
        return value.to_bytes(2, "little")

    raise ValueError(f"Неизвестная мнемоника: {mnemonic}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Этап 2 (вариант 15): ASM -> машинный код (без JSON, с масками полей)"
    )
    # Теперь на вход подаём СРАЗУ ASM-файл, а не JSON:
    parser.add_argument("source", help="путь к ASM-файлу (program.asm)")
    parser.add_argument("bin_output", help="путь к выходному бинарному файлу (program.bin)")
    parser.add_argument(
        "--test",
        action="store_true",
        help="режим теста: вывод байт каждой команды в формате 0x..",
    )
    args = parser.parse_args()

    # Строим IR в памяти (список словарей) – никакого JSON.
    ir = parse_program(args.source)

    code_bytes = bytearray()

    for inst in ir:
        encoded = encode_instruction(inst)
        code_bytes.extend(encoded)

        if args.test:
            hex_bytes = ", ".join(f"0x{b:02X}" for b in encoded)
            print(f"{inst['mnemonic']}: {hex_bytes}")

    # Записываем результат ассемблирования в двоичный файл
    Path(args.bin_output).write_bytes(code_bytes)

    # Выводим размер файла в байтах
    print(f"Размер двоичного файла: {len(code_bytes)} байт")


if __name__ == "__main__":
    main()

