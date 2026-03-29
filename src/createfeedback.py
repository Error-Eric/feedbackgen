"""
This file should not be used, unless save to file function is being developed in further versions.
This file, however, provides the format that should be used in a cell.
"""

from openpyxl import load_workbook, Workbook
from openpyxl.utils import get_column_letter
from openpyxl.utils.datetime import from_excel
from openpyxl.styles import PatternFill, Font, Border, Side, Alignment
from tkinter import Tk, filedialog
from datetime import datetime

def open_file():
    root = Tk()
    root.withdraw()
    return filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx")])

def save_file():
    root = Tk()
    root.withdraw()
    return filedialog.asksaveasfilename(defaultextension=".xlsx")

def parse(ws, col):
    students = []
    while ws.cell(3, col).value:
        students.append(ws.cell(3, col).value)
        col += 1
    return students

def weekday_cn(date):
    week = ["周一","周二","周三","周四","周五","周六","周日"]
    return week[date.weekday()]

def format_date_cn(date):
    return f"{date.month}月{date.day}日"

COLORS = {
    "Dark Blue": "009193",
    "White": "FFFFFF",
    "Light Green": "70AD47",
    "Gold": "FFD700",
    "Black": "000000"
}

def fill_and_format(cell, content):
    cell.value = content
    cell.fill = PatternFill("solid", fgColor=COLORS["Dark Blue"])
    cell.font = Font(color=COLORS["White"], name = "微软雅黑") # White font
    cell.alignment = Alignment(horizontal="center",  vertical="center", wrap_text=True) # Center alignment


def main():
    template = open_file()
    if not template:
        print("Cancelled")
        return

    wb_template = load_workbook(template)

    m = int(input("Number of dates: "))
    dates = []

    for i in range(m):
        s = input("Date (YYYY-MM-DD): ")
        dates.append(datetime.strptime(s,"%Y-%m-%d"))

    feedback_existing = input("Append to existing feedback file? (enter for none): ").strip()

    if feedback_existing:
        wb_out = load_workbook(feedback_existing)
    else:
        wb_out = Workbook()
        wb_out.remove(wb_out.active)

    alignment = Alignment(horizontal="center",  vertical="center", wrap_text=True)

    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    classes = []

    for name in wb_template.sheetnames:
        ws = wb_template[name]
        classname = ws["B1"].value
        students = parse(ws, 3)
        classdates = [from_excel(int(excel_dates)) for excel_dates in parse(ws, 5)]
        print(classdates)
        classes.append((name, classname, students, classdates))

    for date in dates:

        classes_today = [class_i for class_i in classes if date in class_i[3]]
        print(classes_today)

        if not classes_today:
            continue

        ws = wb_out.create_sheet(format_date_cn(date))

        ws["A1"].value = f"{format_date_cn(date)}"
        ws["B1"].value = f"{weekday_cn(date)}"

        ws.row_dimensions[1].fill = PatternFill( "solid", fgColor=COLORS["Light Green"])

        start_row = 4

        max_students = max(len(s) for _,_,s in classes_today)
        for col in range(3, 3 + max_students + 1):
            letter = get_column_letter(col)
            ws.column_dimensions[letter].width = 15

        for code, cname, students in classes_today:

            width = len(students)+1
            height = 8

            ws.cell(start_row-1,3).value = f"{code}\n{cname}"
            ws.cell(start_row-1,3).fill = PatternFill("solid", fgColor=COLORS["Gold"])
            ws.cell(start_row-1,3).font = Font(color=COLORS["Black"], name = "微软雅黑")

            ws.row_dimensions[start_row-1].height = 30
            ws.cell(start_row-1,3).alignment = Alignment(wrap_text=True)

            labels = [
                "日期","时间","学生","作业情况",
                "08:30-10:00","10:15-11:45","13:00-14:30",
                "14:45-16:15","16:30-18:00","18:45-20:15"
            ]

            for r in range(height):
                fill_and_format(ws.cell(start_row+r,3), labels[r])
                ws.row_dimensions[start_row+r].height = 20

            for c,s in enumerate(students, start=4):
                fill_and_format(ws.cell(start_row+2,c), s)

            for c in range(width)[1:]:
                fill_and_format(ws.cell(start_row,c+3), format_date_cn(date))
                fill_and_format(ws.cell(start_row+1,c+3), weekday_cn(date))

            for r in range(height):
                for c in range(width):
                    ws.cell(start_row+r,3+c).border = border
                    ws.cell(start_row+r,3+c).alignment = alignment

            start_row += height + 2

    save = save_file()
    wb_out.save(save)

if __name__ == "__main__":
    main()

"""
Rewrite this file using database.py as input. No need for file input/output now.
There will be an additional master widget input inwhich the formatted feedback form should be displayed.
It can be noticed that there are only around 2 types of cell formats.
The left 80% of the master widget is the table.
Should be a x-y scrollable table.
The cell should be clickable and selectable.
The right 20% is the sidebar with some buttons.
The cell text content should be editable after double click.
The cell format should be editable using the right buttons, whose details will be implemented later.
Minimize the comments as long as the logic is clear.
"""