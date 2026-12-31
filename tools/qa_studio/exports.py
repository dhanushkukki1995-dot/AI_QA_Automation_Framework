"""QAForge | Export reviewed cases without executing cell formulas."""

import csv
import io
import json
import textwrap
from collections import Counter

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from .feature_writer import feature_bytes, feature_name, tags


def export(rows: list[dict], fmt: str) -> bytes:
    columns = ("type", "title", "given", "when", "then")
    columns += tuple(
        k for k in ("evidence", "assumption") if any(k in row for row in rows)
    )
    table = [[key.title() for key in columns]] + [
        [row.get(k, "") for k in columns] for row in rows
    ]
    if fmt == "json":
        return json.dumps(rows, indent=2, ensure_ascii=False).encode()
    if fmt == "feature":
        return feature_bytes(rows)
    if fmt == "csv":
        output = io.StringIO(newline="")
        writer = csv.writer(output, quoting=csv.QUOTE_ALL)
        for line in table:
            writer.writerow(
                [
                    "'" + cell if cell.startswith(("=", "+", "-", "@")) else cell
                    for cell in line
                ]
            )
        return output.getvalue().encode("utf-8-sig")
    if fmt != "xlsx":
        raise ValueError("Unsupported format.")
    book = Workbook()
    sheet = book.active
    sheet.title = "Reviewed cases"
    sheet.freeze_panes = "A2"
    headings = {
        "type": "Type",
        "title": "Case ID and title",
        "given": "Given (setup and data)",
        "when": "When (test steps)",
        "then": "Then (expected results)",
        "assumption": "Environment and assumptions",
        "evidence": "Requirement excerpt",
    }
    book.properties.title = feature_name(rows)
    sheet.append([headings[key] for key in columns] + ["Coverage tags"])
    counts = Counter(row["assumption"] for row in rows if row.get("assumption"))
    shared = {
        text: f"A{i}"
        for i, text in enumerate((t for t, n in counts.items() if n > 1), 1)
    }
    if shared:
        notes = book.create_sheet("Shared assumptions")
        notes.append(["ID", "Applies to", "Assumption"])
        for text, ref in shared.items():
            affected = [
                f"TC_{i:02d}"
                for i, row in enumerate(rows, 1)
                if row.get("assumption") == text
            ]
            notes.append([ref, ", ".join(affected), text])
        for col, width in zip("ABC", (10, 32, 80), strict=True):
            notes.column_dimensions[col].width = width
        notes.freeze_panes = "A2"
        for line in notes.rows:
            notes.row_dimensions[line[0].row].height = 30 if line[0].row == 1 else 150
            for cell in line:
                cell.data_type = "s"
                cell.alignment = Alignment(wrap_text=True, vertical="center", indent=1)
                if cell.row == 1:
                    cell.fill = PatternFill("solid", fgColor="173653")
                    cell.font = Font(bold=True, color="FFFFFF")
    for number, row in enumerate(rows, 1):
        cells = row.copy()
        if cells.get("assumption") in shared:
            cells["assumption"] = "Shared assumptions · " + shared[row["assumption"]]
        cells["title"] = f"TC_{number:02d}\n{row['title']}"
        for key in ("given", "when", "then"):
            cells[key] = f"{key.title()} {row[key]}"
        sheet.append([cells.get(key, "") for key in columns] + [", ".join(tags(row))])

    colours = {
        "positive": "E6F7F3",
        "negative": "FFEDEF",
        "boundary": "EAF3FF",
        "edge": "F1EDFF",
    }
    widths = [16, 31, 40, 46, 45, 40, 40, 35]
    for cells in sheet.rows:
        index = cells[0].row
        height = 30 if index == 1 else 119
        for cell in cells:
            cell.data_type = "s"
            width = widths[cell.column - 1]
            cell.alignment = Alignment(wrap_text=True, vertical="center", indent=1)
            if index == 1:
                sheet.column_dimensions[cell.column_letter].width = width
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="173653")
                continue
            lines = sum(
                max(1, len(textwrap.wrap(line, width - 6)))
                for line in cell.value.splitlines()
            )
            height = max(height, 17 * lines + 12)
            cell.font = Font(bold=cell.column < 3, color="173653")
            colour = (
                colours[cells[0].value]
                if cell.column == 1
                else ("F4F7F9" if index % 2 else "FFFFFF")
            )
            cell.fill = PatternFill("solid", fgColor=colour)
        sheet.row_dimensions[index].height = min(409, height)
    sheet.sheet_view.zoomScale = 80
    sheet.auto_filter.ref = sheet.dimensions
    binary = io.BytesIO()
    book.save(binary)
    return binary.getvalue()
