"""Print the contents of an .ods spreadsheet as text, one sheet at a time.

Usage: python3 ods_to_text.py <file.ods>

Stdlib only: an .ods file is a zip archive whose content.xml holds the sheets.
"""

import sys
import zipfile
import xml.etree.ElementTree as ET

TABLE_NS = "urn:oasis:names:tc:opendocument:xmlns:table:1.0"
TEXT_NS = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"
NS = {"table": TABLE_NS, "text": TEXT_NS}
MAX_REPEAT = 100


def cell_text(cell: ET.Element) -> str:
    paragraphs = ["".join(p.itertext()) for p in cell.findall("text:p", NS)]
    return " ".join(t for t in paragraphs if t).strip()


def main(path: str) -> None:
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("content.xml"))
    for table in root.iter(f"{{{TABLE_NS}}}table"):
        name = table.get(f"{{{TABLE_NS}}}name", "?")
        print(f"=== Feuille : {name} ===")
        for row in table.findall("table:table-row", NS):
            row_repeat = min(
                int(row.get(f"{{{TABLE_NS}}}number-rows-repeated", "1")), MAX_REPEAT
            )
            cells: list[str] = []
            for cell in row:
                if not cell.tag.endswith("table-cell"):
                    continue
                repeat = min(
                    int(cell.get(f"{{{TABLE_NS}}}number-columns-repeated", "1")),
                    MAX_REPEAT,
                )
                cells.extend([cell_text(cell)] * repeat)
            line = " | ".join(cells).rstrip(" |")
            if line.strip():
                for _ in range(row_repeat):
                    print(line)
        print()


if __name__ == "__main__":
    main(sys.argv[1])
