#!/usr/bin/env python3
# Вариант 15. Этап 3: интерпретатор и операции с памятью (CONST, LOAD, STORE) + дамп XML

import argparse
import xml.etree.ElementTree as ET

# Этап 3, пункт 3:
# Коды операций варианта 15.
OP_CONST  = 151
OP_LOAD   = 195
OP_STORE  = 209
OP_BITREV = 163  # декодируем на будущее (этап 4)

# Этап 3, пункт 3:
# Реализация модели памяти УВМ:
MEM_SIZE = 65536         # память данных (отдельно от памяти команд)
ACC_INIT = 0             # регистр-аккумулятор (одно целое значение)


def bytes_to_int_le(data: bytes, start: int, size: int) -> int:
    # Этап 3, пункт 4: чтение целого из байтов машинного кода.
    value = 0
    for i in range(size):
        value |= data[start + i] << (8 * i)
    return value


def decode(program: bytes, pc: int):
    """
    Этап 3, пункт 4:
    Декодирование инструкции из бинарного файла в промежуточное представление
    для интерпретатора (mnemonic, B, size).
    """
    A = program[pc]

    if A == OP_CONST:
        size = 3
        val = bytes_to_int_le(program, pc, size)
        B = (val >> 8) & ((1 << 13) - 1)  # 13 бит
        ir = {"mnemonic": "CONST", "B": B, "size": size}

    elif A == OP_LOAD:
        size = 4
        val = bytes_to_int_le(program, pc, size)
        B = (val >> 8) & ((1 << 23) - 1)  # 23 бита адреса
        ir = {"mnemonic": "LOAD", "B": B, "size": size}

    elif A == OP_STORE:
        size = 4
        val = bytes_to_int_le(program, pc, size)
        B = (val >> 8) & ((1 << 23) - 1)
        ir = {"mnemonic": "STORE", "B": B, "size": size}

    elif A == OP_BITREV:
        # На этапе 3 команда bitreverse() ещё не выполняется,
        # но мы умеем её декодировать (подготовка к этапу 4).
        size = 2
        val = bytes_to_int_le(program, pc, size)
        B = (val >> 8) & 0xFF
        ir = {"mnemonic": "BITREV", "B": B, "size": size}

    else:
        raise ValueError(f"Неизвестный opcode {A} по адресу {pc}")

    return ir, pc + size


def run_program(program: bytes, memory):
    """
    Этап 3, пункт 4 и 5:
    Основной цикл интерпретатора: чтение команды из бинарного файла,
    перевод в IR и выполнение команд CONST, LOAD, STORE.
    """
    acc = ACC_INIT
    pc = 0

    while pc < len(program):
        ir, pc = decode(program, pc)
        m = ir["mnemonic"]

        if m == "CONST":
            # команда загрузки константы: аккумулятор = константа B
            acc = ir["B"]

        elif m == "LOAD":
            # чтение значения из памяти по адресу B в аккумулятор
            addr = ir["B"]
            acc = memory[addr]

        elif m == "STORE":
            # запись аккумулятора в память по адресу B
            addr = ir["B"]
            memory[addr] = acc

        elif m == "BITREV":
            # на этапе 3 битовые вычисления ещё не реализуем (это этап 4)
            pass

    return acc


def dump_memory_xml(memory, start, end, filename):
    """
    Этап 3, пункт 2:
    Дамп памяти УВМ в формате XML, как требует задание.
    """
    if end < start:
        start, end = end, start

    root = ET.Element("memory")
    for addr in range(start, end + 1):
        cell = ET.SubElement(root, "cell")
        cell.set("address", str(addr))
        cell.set("value", str(memory[addr]))

    tree = ET.ElementTree(root)
    tree.write(filename, encoding="utf-8", xml_declaration=True)


def main():
    # Этап 3, пункт 1:
    # Интерпретатор принимает на вход аргументы командной строки:
    #  - путь к бинарному файлу программы,
    #  - путь к XML-файлу дампа памяти,
    #  - диапазон адресов памяти.
    parser = argparse.ArgumentParser(
        description="Вариант 15. Этап 3: интерпретатор + дамп памяти XML"
    )
    parser.add_argument("bin_input", help="бинарный файл программы")
    parser.add_argument("dump_output", help="XML-файл для дампа памяти")
    parser.add_argument("start_addr", type=int, help="начальный адрес дампа")
    parser.add_argument("end_addr", type=int, help="конечный адрес дампа")
    args = parser.parse_args()

    with open(args.bin_input, "rb") as f:
        program = f.read()

    # Этап 3, пункт 3:
    # Память данных отдельна от памяти команд (программа — это 'program').
    memory = [0] * MEM_SIZE

    run_program(program, memory)
    dump_memory_xml(memory, args.start_addr, args.end_addr, args.dump_output)


if __name__ == "__main__":
    main()

