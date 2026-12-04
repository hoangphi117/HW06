import csv
import re
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def read_cli(path: Path) -> str:
    b = path.read_bytes()
    enc = (
        "utf-16"
        if b.startswith((b"\xff\xfe", b"\xfe\xff")) or b"\x00" in b[:40]
        else "utf-8"
    )
    return ANSI_RE.sub("", b.decode(enc, errors="replace"))


def parse_failures(cli_path: Path) -> dict[str, list[str]]:
    txt = read_cli(cli_path)
    failures: dict[str, list[str]] = {}
    in_failures = False
    cur_msg = ""
    for line in txt.splitlines():
        if "#  failure" in line:
            in_failures = True
            continue
        if in_failures:
            m_num = re.match(r"^\s*\d+\.\s+\S+\s+(.*)$", line)
            if m_num:
                cur_msg = m_num.group(1).strip()
            m_inside = re.search(r'inside "([^"]+)"', line)
            if m_inside:
                tc_m = re.search(r"(TC_FR\d+_\d+)", m_inside.group(1))
                if tc_m:
                    failures.setdefault(tc_m.group(1), []).append(cur_msg)
    return failures


def map_bug_refs(fr: str) -> dict[str, str]:
    if fr == "FR-03":
        return {
            "TC_FR03_001": "BUG-FR03-03 (#3)",
            "TC_FR03_003": "BUG-FR03-06 (#7)",
            "TC_FR03_004": "BUG-FR03-06 (#7)",
            "TC_FR03_005": "BUG-FR03-06 (#7)",
            "TC_FR03_006": "BUG-FR03-06 (#7)",
            "TC_FR03_007": "BUG-FR03-06 (#7)",
            "TC_FR03_009": "BUG-FR03-05 (#5)",
            "TC_FR03_021": "BUG-FR03-03 (#3)",
            "TC_FR03_028": "BUG-FR03-03 (#3)",
            "TC_FR03_029": "BUG-FR03-01 (#1)",
            "TC_FR03_032": "BUG-FR03-04 (#4)",
            "TC_FR03_035": "BUG-FR03-06 (#7)",
            "TC_FR03_037": "BUG-FR03-07 (#6)",
            "TC_FR03_039": "BUG-FR03-01 (#1)",
            "TC_FR03_041": "BUG-FR03-06 (#7)",
            "TC_FR03_043": "BUG-FR03-06 (#7)",
            "TC_FR03_044": "BUG-FR03-02 (#2)",
        }
    if fr == "FR-07":
        m = {f"TC_FR07_{i:03d}": "BUG-FR07-05 (#12)" for i in range(3, 15)}
        m.update(
            {
                "TC_FR07_017": "BUG-FR07-03 (#10)",
                "TC_FR07_018": "BUG-FR07-03 (#10)",
                "TC_FR07_019": "BUG-FR07-03 (#10)",
                "TC_FR07_020": "BUG-FR07-04 (#11)",
                "TC_FR07_021": "BUG-FR07-04 (#11)",
                "TC_FR07_022": "BUG-FR07-03 (#10)",
                "TC_FR07_029": "BUG-FR07-05 (#12)",
                "TC_FR07_037": "BUG-FR07-05 (#12)",
                "TC_FR07_039": "BUG-FR07-01 (#8)",
                "TC_FR07_040": "BUG-FR07-01 (#8), BUG-FR07-03 (#10)",
                "TC_FR07_041": "BUG-FR07-01 (#8)",
                "TC_FR07_043": "BUG-FR07-05 (#12)",
                "TC_FR07_044": "BUG-FR07-02 (#9)",
            }
        )
        return m
    if fr == "FR-17":
        m = {f"TC_FR17_{i:03d}": "BUG-FR17-05 (#17)" for i in range(3, 14)}
        m.update(
            {
                "TC_FR17_014": "BUG-FR17-04 (#16)",
                "TC_FR17_017": "BUG-FR17-02 (#14)",
                "TC_FR17_020": "BUG-FR17-04 (#16)",
                "TC_FR17_021": "BUG-FR17-04 (#16)",
                "TC_FR17_026": "BUG-FR17-01 (#13)",
                "TC_FR17_027": "BUG-FR17-01 (#13)",
                "TC_FR17_028": "BUG-FR17-01 (#13)",
                "TC_FR17_038": "BUG-FR17-05 (#17)",
                "TC_FR17_039": "BUG-FR17-05 (#17)",
                "TC_FR17_040": "BUG-FR17-05 (#17)",
                "TC_FR17_041": "BUG-FR17-05 (#17)",
                "TC_FR17_042": "BUG-FR17-02 (#14)",
                "TC_FR17_043": "BUG-FR17-03 (#15)",
                "TC_FR17_044": "BUG-FR17-01 (#13)",
            }
        )
        return m
    return {}


def main() -> None:
    wb = openpyxl.Workbook()
    ws_sum = wb.active
    ws_sum.title = "Test_Summary"

    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    hdr_fill = PatternFill("solid", fgColor="1E3A8A")
    hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    subhdr_fill = PatternFill("solid", fgColor="EFF6FF")
    bold_font = Font(name="Calibri", size=11, bold=True, color="0F172A")
    reg_font = Font(name="Calibri", size=10, color="0F172A")

    fills = {
        "PASS": PatternFill("solid", fgColor="DCFCE7"),
        "FAIL": PatternFill("solid", fgColor="FEE2E2"),
        "VALID": PatternFill("solid", fgColor="DCFCE7"),
        "INCOMPLETE": PatternFill("solid", fgColor="FEF9C3"),
        "INVALID": PatternFill("solid", fgColor="FEE2E2"),
        "AI_GENERATED": PatternFill("solid", fgColor="E0F2FE"),
        "MANUAL_EXTENSION": PatternFill("solid", fgColor="F3E8FF"),
    }

    ws_sum["A1"] = "EShop SUT (HW06 - API Testing) - Consolidated Test Summary"
    ws_sum["A1"].font = Font(name="Calibri", size=15, bold=True, color="1E3A8A")
    ws_sum["A2"] = (
        "Student ID: 23120320 | SUT: http://localhost:3000 | GitHub: https://github.com/hoangphi117/HW06"
    )
    ws_sum["A2"].font = Font(name="Calibri", size=10, italic=True, color="475569")

    sum_headers = [
        "Pool",
        "FR ID",
        "API Feature & Endpoints",
        "AI Generated",
        "AI Audit VALID",
        "AI Audit INCOMPLETE (Fixed)",
        "AI Audit INVALID (Fixed)",
        "Manual Added",
        "Total TCs",
        "TCs Passed",
        "TCs Failed (Bug Found)",
        "Main Assertions (Pass / Fail)",
        "Data-Driven Iterations (Pass / Fail)",
        "Real Bugs / GitHub Issues",
    ]
    ws_sum.append([])
    ws_sum.append(sum_headers)
    for c_idx in range(1, len(sum_headers) + 1):
        cell = ws_sum.cell(row=4, column=c_idx)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True
        )
        cell.border = border
    ws_sum.row_dimensions[4].height = 32

    configs = [
        (
            "Pool A",
            "FR-03",
            "Forgot & Reset Password\n(POST /api/forgot-password, POST /api/reset-password)",
            "test-cases/fr03_test_cases.csv",
            "reports/newman/fr03_newman_cli.txt",
            "61 (44 / 17)",
            "6 (0 / 6)",
            "7 (#1 - #7)",
        ),
        (
            "Pool B",
            "FR-07",
            "Shopping Cart\n(GET /api/cart, POST /api/cart)",
            "test-cases/fr07_test_cases.csv",
            "reports/newman/fr07_newman_cli.txt",
            "59 (33 / 26)",
            "8 (1 / 7)",
            "5 (#8 - #12)",
        ),
        (
            "Pool C",
            "FR-17",
            "Coupon Management\n(GET /api/coupons, POST/DELETE /api/admin/coupons)",
            "test-cases/fr17_test_cases.csv",
            "reports/newman/fr17_newman_cli.txt",
            "53 (28 / 25)",
            "8 (1 / 7)",
            "5 (#13 - #17)",
        ),
    ]

    totals = {
        "ai": 0,
        "valid": 0,
        "inc": 0,
        "inv": 0,
        "man": 0,
        "tot": 0,
        "pass": 0,
        "fail": 0,
    }

    for pool, fr, desc, csv_path, cli_path, main_assert_str, dd_str, bug_str in configs:
        failures = parse_failures(Path(cli_path))
        bug_map = map_bug_refs(fr)
        with Path(csv_path).open(encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        ai_cnt = sum(1 for r in rows if r["Source"] == "AI_GENERATED")
        man_cnt = sum(1 for r in rows if r["Source"] == "MANUAL_EXTENSION")
        val_cnt = sum(
            1
            for r in rows
            if r["Source"] == "AI_GENERATED" and r["Audit_Status"] == "VALID"
        )
        inc_cnt = sum(
            1
            for r in rows
            if r["Source"] == "AI_GENERATED" and r["Audit_Status"] == "INCOMPLETE"
        )
        inv_cnt = sum(
            1
            for r in rows
            if r["Source"] == "AI_GENERATED" and r["Audit_Status"] == "INVALID"
        )
        fail_cnt = sum(1 for r in rows if r["TC_ID"] in failures)
        pass_cnt = len(rows) - fail_cnt

        totals["ai"] += ai_cnt
        totals["valid"] += val_cnt
        totals["inc"] += inc_cnt
        totals["inv"] += inv_cnt
        totals["man"] += man_cnt
        totals["tot"] += len(rows)
        totals["pass"] += pass_cnt
        totals["fail"] += fail_cnt

        ws_sum.append(
            [
                pool,
                fr,
                desc,
                ai_cnt,
                val_cnt,
                inc_cnt,
                inv_cnt,
                man_cnt,
                len(rows),
                pass_cnt,
                fail_cnt,
                main_assert_str,
                dd_str,
                bug_str,
            ]
        )
        r_idx = ws_sum.max_row
        ws_sum.row_dimensions[r_idx].height = 34
        for c_idx in range(1, len(sum_headers) + 1):
            cell = ws_sum.cell(row=r_idx, column=c_idx)
            cell.font = bold_font if c_idx in (2, 9) else reg_font
            cell.border = border
            cell.alignment = Alignment(
                horizontal="left" if c_idx == 3 else "center",
                vertical="center",
                wrap_text=True,
            )

        ws = wb.create_sheet(title=fr)
        detail_headers = [
            "TC_ID",
            "FR_ID",
            "Endpoint",
            "Technique",
            "Title",
            "Preconditions",
            "Input_Payload",
            "Expected_Status",
            "Expected_Behavior",
            "Source",
            "Audit_Status",
            "Audit_Notes",
            "Execution_Status",
            "Failure_Reason / Bug_Ref",
        ]
        ws.append(detail_headers)
        for c_idx in range(1, len(detail_headers) + 1):
            cell = ws.cell(row=1, column=c_idx)
            cell.fill = hdr_fill
            cell.font = hdr_font
            cell.alignment = Alignment(
                horizontal="center", vertical="center", wrap_text=True
            )
            cell.border = border
        ws.row_dimensions[1].height = 28
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = (
            f"A1:{get_column_letter(len(detail_headers))}{len(rows) + 1}"
        )

        for row in rows:
            tc_id = row["TC_ID"]
            is_fail = tc_id in failures
            exec_status = "FAIL" if is_fail else "PASS"
            reason_parts = []
            if tc_id in bug_map:
                reason_parts.append(bug_map[tc_id])
            if is_fail:
                reason_parts.append("; ".join(dict.fromkeys(failures[tc_id])))
            reason = (
                " | ".join(reason_parts)
                if reason_parts
                else "Passed all Newman assertions"
            )

            vals = [
                row["TC_ID"],
                row["FR_ID"],
                row["Endpoint"],
                row["Technique"],
                row["Title"],
                row["Preconditions"],
                row["Input_Payload"],
                row["Expected_Status"],
                row["Expected_Behavior"],
                row["Source"],
                row["Audit_Status"],
                row["Audit_Notes"],
                exec_status,
                reason,
            ]
            ws.append(vals)
            rr = ws.max_row
            ws.row_dimensions[rr].height = 36
            for c_idx in range(1, len(detail_headers) + 1):
                cell = ws.cell(row=rr, column=c_idx)
                cell.font = reg_font
                cell.border = border
                cell.alignment = Alignment(
                    horizontal="center" if c_idx in (1, 2, 8, 10, 11, 13) else "left",
                    vertical="top",
                    wrap_text=True,
                )
                val_str = str(cell.value or "")
                if c_idx in (10, 11, 13) and val_str in fills:
                    cell.fill = fills[val_str]
                    cell.font = Font(name="Calibri", size=10, bold=True, color="0F172A")

        col_widths = [15, 8, 25, 22, 36, 30, 42, 15, 42, 19, 14, 38, 16, 42]
        for idx, w in enumerate(col_widths, 1):
            ws.column_dimensions[get_column_letter(idx)].width = w

    ws_sum.append(
        [
            "TOTAL",
            "3 APIs",
            "EShop SUT (FR-03 + FR-07 + FR-17)",
            totals["ai"],
            totals["valid"],
            totals["inc"],
            totals["inv"],
            totals["man"],
            totals["tot"],
            totals["pass"],
            totals["fail"],
            "173 (105 / 68)",
            "22 (2 / 20)",
            "17 Real Bugs (#1 - #17)",
        ]
    )
    tr = ws_sum.max_row
    ws_sum.row_dimensions[tr].height = 28
    for c_idx in range(1, len(sum_headers) + 1):
        cell = ws_sum.cell(row=tr, column=c_idx)
        cell.fill = subhdr_fill
        cell.font = bold_font
        cell.border = border
        cell.alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True
        )

    sum_widths = [10, 10, 44, 13, 12, 16, 15, 13, 11, 12, 16, 22, 22, 22]
    for idx, w in enumerate(sum_widths, 1):
        ws_sum.column_dimensions[get_column_letter(idx)].width = w

    out_xlsx = Path("test-cases/EShop_HW06_Test_Cases.xlsx")
    wb.save(out_xlsx)
    print(f"Saved {out_xlsx} cleanly! Totals: {totals}")


if __name__ == "__main__":
    main()
