"""Сохранение включительного диапазона памяти в XML."""

import xml.etree.ElementTree as ET


def validate_range(size, start, end):
    """Проверить обе границы до исполнения и создания файла."""
    if not 0 <= start <= end < size:
        raise ValueError(f"неверный диапазон памяти: {start}..{end}")


def save_dump(memory, path, start, end):
    """Сохранить каждую ячейку, включая нулевые и обе границы."""
    validate_range(len(memory), start, end)
    root = ET.Element("memory", start=str(start), end=str(end))
    for address in range(start, end + 1):
        cell = ET.SubElement(root, "cell", address=str(address))
        cell.text = str(memory[address])
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    path.parent.mkdir(parents=True, exist_ok=True)
    tree.write(path, encoding="utf-8", xml_declaration=True)
