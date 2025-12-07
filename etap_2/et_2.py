#!/usr/bin/env python3
# Вариант 15. Этап 2: промежуточное представление -> машинный код

import argparse
import json

# Этап 2, пункт 1:
# Вспомогательная функция преобразования целого числа в последовательность байтов
# в формате little-endian (младший байт первый).
def int_to_bytes_le(value: int, size: int) -> bytes:
    return bytes((value >> (8 * i)) & 0xFF for i in range(size))


# Этап 2, пункт 1:
# Реализация побитовой упаковки каждой команды по схемам из спецификации варианта 15.

def encode_const(inst):
    # CONST: A:0–7, B:8–20, размер 3 байта.
    A = inst["A"]
    B = inst["B"]
    instr = A | (B << 8)
    return int_to_bytes_le(instr, 3)


def encode_load(inst):
    # LOAD: A:0–7, B:8–30, размер 4 байта.
    A = inst["A"]
    B = inst["B"]
    instr = A | (B << 8)
    return int_to_bytes_le(instr, 4)


def encode_store(inst):
    # STORE: A:0–7, B:8–30, размер 4 байта.
    A = inst["A"]
    B = inst["B"]
    instr = A | (B << 8)
    return int_to_bytes_le(instr, 4)


def encode_bitrev(inst):
    # BITREV: A:0–7, B:8–15 (смещение), размер 2 байта.
    A = inst["A"]
    B = inst["B"]
    instr = A | (B << 8)
    return int_to_bytes_le(instr, 2)


# Этап 2, пункт 1:
# Общая функция выбора нужной схемы кодирования.
def encode_instruction(inst):
    m = inst["mnemonic"].upper()
    if m == "CONST":
        return encode_const(inst)
    if m == "LOAD":
        return encode_load(inst)
    if m == "STORE":
        return encode_store(inst)
    if m == "BITREV":
        return encode_bitrev(inst)
    raise ValueError("Неизвестная команда: " + m)


def main():
    # Этап 2, пункт 1:
    # CLI-интерфейс: путь к IR, путь к бинарнику, режим тестирования.
    parser = argparse.ArgumentParser(
        description="Вариант 15. Этап 2: IR -> машинный код"
    )
    parser.add_argument("ir_input", help="JSON с промежуточным представлением")
    parser.add_argument("bin_output", help="выходной бинарный файл")
    parser.add_argument(
        "--test",
        action="store_true",
        help="выводить байты каждой команды для сверки с тестами спецификации",
    )
    args = parser.parse_args()

    # Чтение IR, полученного на этапе 1.
    with open(args.ir_input, "r", encoding="utf-8") as f:
        ir = json.load(f)

    binary = bytearray()

    # Этап 2, пункт 1 и 4:
    # Трансляция каждой команды IR в машинное представление и накопление байтов.
    for inst in ir:
        code = encode_instruction(inst)
        binary.extend(code)
        if args.test:
            print(", ".join(f"0x{b:02X}" for b in code))

    # Этап 2, пункт 2:
    # Записываем результат ассемблирования в двоичный выходной файл.
    with open(args.bin_output, "wb") as f:
        f.write(binary)

    # Этап 2, пункт 3:
    # Выводим число ассемблированных байт.
    print("Размер бинарного файла:", len(binary), "байт")


if __name__ == "__main__":
    main()
