#!/usr/bin/env python3
"""Generate office-ready Excel (.xlsx) and UTF-8 BOM CSV exports from canonical data."""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent

HEADER_FILL_BLUE = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
HEADER_FILL_GREEN = PatternFill(start_color="15803D", end_color="15803D", fill_type="solid")
HEADER_FONT = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
CELL_FONT = Font(name="Segoe UI", size=10)
THIN_BORDER = Border(
    left=Side(style="thin", color="D1D5DB"),
    right=Side(style="thin", color="D1D5DB"),
    top=Side(style="thin", color="D1D5DB"),
    bottom=Side(style="thin", color="D1D5DB"),
)


def style_ws(ws: Any, is_rtl: bool = True, header_fill: PatternFill = HEADER_FILL_BLUE) -> None:
    ws.views.sheetView[0].rightToLeft = is_rtl
    ws.freeze_panes = "A2"
    for col_idx, col in enumerate(ws.columns, 1):
        header_cell = ws.cell(row=1, column=col_idx)
        header_cell.fill = header_fill
        header_cell.font = HEADER_FONT
        header_cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.row_dimensions[1].height = 28

        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = get_column_letter(col_idx)
        ws.column_dimensions[col_letter].width = max(max_len + 5, 14)

        for row_idx in range(2, ws.max_row + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.font = CELL_FONT
            cell.border = THIN_BORDER
            if isinstance(cell.value, (int, float)) or (isinstance(cell.value, str) and cell.value.isdigit()):
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(vertical="center")


def write_utf8_bom_csv(path: Path, headers: list[str], rows: list[list[Any]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Export algeria-geo Excel and CSV tables.")
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--out", type=Path, default=None, help="Output directory (defaults to <root>/exports)")
    args = ap.parse_args(argv)

    root: Path = args.root
    out_dir: Path = args.out or (root / "exports")
    out_dir.mkdir(parents=True, exist_ok=True)

    raw_wilayas = json.loads((root / "data" / "wilayas.json").read_text(encoding="utf-8"))
    raw_dairas = json.loads((root / "data" / "dairas.json").read_text(encoding="utf-8"))
    raw_communes = json.loads((root / "data" / "communes.json").read_text(encoding="utf-8"))

    dc = Counter(d["wilaya_code"] for d in raw_dairas)
    cc = Counter(c["wilaya_code"] for c in raw_communes)

    wilayas = sorted(
        [{
            **w,
            "dairas_count": dc[w["code"]],
            "communes_count": cc[w["code"]],
            "is_new_wilaya": int(w["code"]) > 58,
        } for w in raw_wilayas],
        key=lambda x: int(x["code"]),
    )
    w_map = {w["code"]: w for w in wilayas}

    dairas = sorted(
        raw_dairas,
        key=lambda d: (int(d["wilaya_code"]), int(d["code"]) if d["code"].isdigit() else d["code"]),
    )
    d_map = {d["code"]: d for d in dairas}

    communes = sorted(
        raw_communes,
        key=lambda c: (int(c["wilaya_code"]), int(c["code"]) if c["code"].isdigit() else c["code"]),
    )

    # 1. Simplified 5-column workbook & CSV
    wb_simple = openpyxl.Workbook()
    ws_simple = wb_simple.active
    ws_simple.title = "بلديات الجزائر - 69 ولاية"
    headers_simple = ["البلدية", "Commune", "الرمز البريدي", "الولاية", "رقم الولاية"]
    ws_simple.append(headers_simple)
    simple_rows: list[list[Any]] = []
    for c in communes:
        w = w_map.get(c["wilaya_code"])
        w_name_ar = w["name_ar"] if w else ""
        row = [f"بلدية {c['name_ar']}", c["name_fr"], c.get("post_code") or "", f"ولاية {w_name_ar}", c["wilaya_code"]]
        ws_simple.append(row)
        simple_rows.append(row)
    style_ws(ws_simple, is_rtl=True, header_fill=HEADER_FILL_GREEN)
    wb_simple.save(out_dir / "algeria_communes_69_simple.xlsx")
    write_utf8_bom_csv(out_dir / "algeria_communes_69_simple.csv", headers_simple, simple_rows)

    # 2. Comprehensive 4-sheet workbook & CSV
    wb_comp = openpyxl.Workbook()
    wb_comp.remove(wb_comp.active)

    ws_all = wb_comp.create_sheet(title="قائمة شاملة - All")
    all_headers = [
        "رقم الولاية\nN° Wilaya",
        "اسم الولاية (عربي)\nNom Wilaya (Ar)",
        "اسم الولاية (فرنسي)\nNom Wilaya (Fr)",
        "رمز الدائرة\nCode Daïra",
        "اسم الدائرة (عربي)\nNom Daïra (Ar)",
        "اسم الدائرة (فرنسي)\nNom Daïra (Fr)",
        "رمز البلدية\nCode Commune",
        "اسم البلدية (عربي)\nNom Commune (Ar)",
        "اسم البلدية (فرنسي)\nNom Commune (Fr)",
        "الرمز البريدي\nCode Postal",
        "خط العرض\nLatitude",
        "خط الطول\nLongitude",
    ]
    ws_all.append(all_headers)
    all_rows_for_csv: list[list[Any]] = []
    for c in communes:
        w = w_map.get(c["wilaya_code"])
        d = d_map.get(c.get("daira_code"))
        row = [
            c["wilaya_code"],
            w["name_ar"] if w else "",
            w["name_fr"] if w else "",
            c.get("daira_code") or "",
            d["name_ar"] if d else "",
            d["name_fr"] if d else "",
            c["code"],
            c["name_ar"],
            c["name_fr"],
            c.get("post_code") or "",
            c["latitude"] if c.get("latitude") is not None else "",
            c["longitude"] if c.get("longitude") is not None else "",
        ]
        ws_all.append(row)
        all_rows_for_csv.append(row)
    style_ws(ws_all, is_rtl=True, header_fill=HEADER_FILL_BLUE)

    ws_w = wb_comp.create_sheet(title="الولايات - Wilayas")
    w_headers = [
        "رقم الولاية\nCode",
        "اسم الولاية (عربي)\nNom (Ar)",
        "اسم الولاية (فرنسي)\nNom (Fr)",
        "اسم الولاية (إنجليزي)\nNom (En)",
        "الإقليم\nRégion",
        "رمز الهاتف\nCode Tél",
        "عدد الدوائر\nNb Daïras",
        "عدد البلديات\nNb Communes",
        "ولاية جديدة (2026)\nNouvelle Wilaya",
    ]
    ws_w.append(w_headers)
    region_ar = {"north": "الشمال", "highlands": "الهضاب العليا", "south": "الجنوب"}
    for w in wilayas:
        ws_w.append([
            w["code"], w["name_ar"], w["name_fr"], w["name_en"],
            region_ar.get(w.get("region", ""), w.get("region", "")),
            w.get("phone_code") or "", w["dairas_count"], w["communes_count"],
            "نعم" if w["is_new_wilaya"] else "لا",
        ])
    style_ws(ws_w, is_rtl=True, header_fill=HEADER_FILL_BLUE)

    ws_d = wb_comp.create_sheet(title="الدوائر - Dairas")
    d_headers = [
        "رمز الدائرة\nCode Daïra",
        "رقم الولاية\nCode Wilaya",
        "اسم الدائرة (عربي)\nNom Daïra (Ar)",
        "اسم الدائرة (فرنسي)\nNom Daïra (Fr)",
        "اسم الولاية (عربي)\nNom Wilaya (Ar)",
        "اسم الولاية (فرنسي)\nNom Wilaya (Fr)",
    ]
    ws_d.append(d_headers)
    for d in dairas:
        w = w_map.get(d["wilaya_code"])
        ws_d.append([
            d["code"], d["wilaya_code"], d["name_ar"], d["name_fr"],
            w["name_ar"] if w else "", w["name_fr"] if w else "",
        ])
    style_ws(ws_d, is_rtl=True, header_fill=HEADER_FILL_BLUE)

    ws_c = wb_comp.create_sheet(title="البلديات - Communes")
    c_headers = [
        "رمز البلدية\nCode Commune",
        "اسم البلدية (عربي)\nNom Commune (Ar)",
        "اسم البلدية (فرنسي)\nNom Commune (Fr)",
        "رمز الدائرة\nCode Daïra",
        "رقم الولاية\nCode Wilaya",
        "الرمز البريدي\nCode Postal",
        "خط العرض\nLatitude",
        "خط الطول\nLongitude",
    ]
    ws_c.append(c_headers)
    for c in communes:
        ws_c.append([
            c["code"], c["name_ar"], c["name_fr"], c.get("daira_code") or "",
            c["wilaya_code"], c.get("post_code") or "",
            c["latitude"] if c.get("latitude") is not None else "",
            c["longitude"] if c.get("longitude") is not None else "",
        ])
    style_ws(ws_c, is_rtl=True, header_fill=HEADER_FILL_BLUE)

    wb_comp.save(out_dir / "algeria_geo_69_wilayas.xlsx")
    write_utf8_bom_csv(
        out_dir / "algeria_complete.csv",
        [h.replace("\n", " / ") for h in all_headers],
        all_rows_for_csv,
    )

    # 3. Clean relational CSV exports (sorted 01..69)
    write_utf8_bom_csv(
        out_dir / "wilayas.csv",
        ["code", "name_ar", "name_fr", "name_en", "region", "phone_code", "dairas_count", "communes_count", "is_new_wilaya"],
        [[w["code"], w["name_ar"], w["name_fr"], w["name_en"], w.get("region", ""), w.get("phone_code") or "",
          w["dairas_count"], w["communes_count"], str(w["is_new_wilaya"]).lower()] for w in wilayas],
    )
    write_utf8_bom_csv(
        out_dir / "dairas.csv",
        ["code", "wilaya_code", "name_ar", "name_fr"],
        [[d["code"], d["wilaya_code"], d["name_ar"], d["name_fr"]] for d in dairas],
    )
    write_utf8_bom_csv(
        out_dir / "communes.csv",
        ["code", "daira_code", "wilaya_code", "name_ar", "name_fr", "post_code", "latitude", "longitude"],
        [[c["code"], c.get("daira_code") or "", c["wilaya_code"], c["name_ar"], c["name_fr"],
          c.get("post_code") or "", c.get("latitude") if c.get("latitude") is not None else "",
          c.get("longitude") if c.get("longitude") is not None else ""] for c in communes],
    )

    print(f"Exported Excel & CSV distributions to {out_dir.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
