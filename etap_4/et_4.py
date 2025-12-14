#!/usr/bin/env python3
# Вариант 15. Этап 4: интерпретатор с реализацией команды bitreverse()

import argparse
import xml.etree.ElementTree as ET

OP_CONST  = 151
OP_LOAD   = 195
OP_STORE  = 209
OP_BITREV = 163

MEM_SIZE = 65536
ACC_INIT = 0


def bytes_to_int_le(data: bytes, start: int, size: int) -> int:
    # Та же вспомогательная функция, что и на этапе 3.
    value = 0
    for i in range(size):
        value |= data[start + i] << (8 * i)
    return value


def decode(program: bytes, pc: int):
    """
    Этап 4, пункт 1:
    Декодирование всех команд, включая BITREV, по схемам бит варианта 15.
    """
    A = program[pc]

    if A == OP_CONST:
        size = 3
        val = bytes_to_int_le(program, pc, size)
        B = (val >> 8) & ((1 << 13) - 1)
        ir = {"mnemonic": "CONST", "B": B, "size": size}

    elif A == OP_LOAD:
        size = 4
        val = bytes_to_int_le(program, pc, size)
        B = (val >> 8) & ((1 << 23) - 1)
        ir = {"mnemonic": "LOAD", "B": B, "size": size}

    elif A == OP_STORE:
        size = 4
        val = bytes_to_int_le(program, pc, size)
        B = (val >> 8) & ((1 << 23) - 1)
        ir = {"mnemonic": "STORE", "B": B, "size": size}

    elif A == OP_BITREV:
        size = 2
        val = bytes_to_int_le(program, pc, size)
        B = (val >> 8) & 0xFF   # смещение
        ir = {"mnemonic": "BITREV", "B": B, "size": size}

    else:
        raise ValueError(f"Неизвестный opcode {A} по адресу {pc}")

    return ir, pc + size


# Этап 4, пункт 1:
# Собственно реализация вычислительной операции bitreverse().
def bitreverse32(x: int) -> int:
    # Разворачиваем 32 бита числа x.
    x &= 0xFFFFFFFF
    res = 0
    for _ in range(32):
        res = (res << 1) | (x & 1)
        x >>= 1
    return res & 0xFFFFFFFF


def run_program(program: bytes, memory):
    """
    Этап 4, пункт 1 и 2:
    Основной цикл интерпретатора, теперь с поддержкой команды BITREV.
    """
    acc = ACC_INIT
    pc = 0

    while pc < len(program):
        ir, pc = decode(program, pc)
        m = ir["mnemonic"]

        if m == "CONST":
            acc = ir["B"]

        elif m == "LOAD":
            addr = ir["B"]
            acc = memory[addr]

        elif m == "STORE":
            addr = ir["B"]
            memory[addr] = acc

        elif m == "BITREV":
            # Этап 4, пункт 1:
            # Операнд: значение в памяти по адресу (ACC + смещение B).
            offset = ir["B"]
            addr = acc + offset
            value = memory[addr]

            # Этап 4, пункт 1:
            # Результат: регистр-аккумулятор = bitreverse(операнд).
            acc = bitreverse32(value)

    return acc


def dump_memory_xml(memory, start, end, filename):
    # Сохраняем память в XML, чтобы можно было проверить результат тестовой программы.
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
    # Этап 4, пункт 2:
    # CLI: бинарный файл программы, файл дампа и диапазон адресов.
    parser = argparse.ArgumentParser(
        description="Вариант 15. Этап 4: интерпретатор с bitreverse()"
    )
    parser.add_argument("bin_input", help="бинарный файл программы")
    parser.add_argument("dump_output", help="XML-файл для дампа памяти")
    parser.add_argument("start_addr", type=int, help="начальный адрес дампа")
    parser.add_argument("end_addr", type=int, help="конечный адрес дампа")
    args = parser.parse_args()

    with open(args.bin_input, "rb") as f:
        program = f.read()

    memory = [0] * MEM_SIZE
    run_program(program, memory)
    dump_memory_xml(memory, args.start_addr, args.end_addr, args.dump_output)


if __name__ == "__main__":
    # Этап 4, пункт 3:
    # Запуск интерпретатора и сохранение результата этапа (дамп + коммит — вне кода).
    main()

