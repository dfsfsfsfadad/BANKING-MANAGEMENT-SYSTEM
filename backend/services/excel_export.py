from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


def create_excel_report(finance, activity):
    wb = Workbook()
    ws = wb.active
    ws.title = "Finance"

    def sheet(name, headers, rows):
        if name == "Finance":
            target = ws
        else:
            target = wb.create_sheet(name)

        target.append(headers)

        for row in rows:
            target.append(row)

        for cell in target[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                "solid", fgColor="1E293B"
            )
            cell.alignment = Alignment(horizontal="center")

        target.freeze_panes = "A2"
        target.auto_filter.ref = target.dimensions

        for column in target.columns:
            letter = get_column_letter(column[0].column)
            width = max(
                len(str(cell.value or ""))
                for cell in column
            )
            target.column_dimensions[letter].width = min(
                max(width + 3, 14), 35
            )

    sheet(
        "Finance",
        ["Currency", "Income", "Expense", "Net"],
        [
            [
                r["currency"],
                r["income"] or 0,
                r["expense"] or 0,
                (r["income"] or 0) - (r["expense"] or 0)
            ]
            for r in finance["totals"]
        ]
    )

    sheet(
        "Monthly",
        ["Month", "Currency", "Income", "Expense"],
        [
            [
                r["month"],
                r["currency"],
                r["income"] or 0,
                r["expense"] or 0
            ]
            for r in finance["monthly"]
        ]
    )

    sheet(
        "Activity",
        ["Date (UTC)", "Success", "Failed"],
        [
            [r["day"], r["success"], r["failed"]]
            for r in activity["daily"]
        ]
    )

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output
