"""
This file is no longer in use
"""

import re
from openpyxl import Workbook
from openpyxl.styles import Font
from tkinter import Tk, filedialog

def valid_code(code):
    return re.match(r"^[A-Za-z0-9_\-]+$", code)

def choose_save_file():
    root = Tk()
    root.withdraw()
    path = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Excel file", "*.xlsx")]
    )
    return path

def main():
    n = int(input("Number of classes: "))
    codes = []

    for i in range(n):
        code = input(f"Class code {i+1}: ").strip()

        if not valid_code(code):
            raise ValueError(f"Invalid class code: {code}")

        if code in codes:
            raise ValueError(f"Duplicate class code: {code}")

        codes.append(code)


    save_path = choose_save_file()
    if not save_path:
        print("Cancelled.")
        return

    wb = Workbook()
    wb.remove(wb.active)

    bold = Font(bold=True)

    for code in codes:
        ws = wb.create_sheet(code)

        ws["A1"] = "Class Name:"
        ws["A1"].font = bold
        ws["B1"] = "<Input class name here>"

        ws["A3"] = "Students:"
        ws["A3"].font = bold
        ws["B3"] = "Enter student names horizontally →"

        ws["A5"] = "Class Dates:"
        ws["A5"].font = bold
        ws["B5"] = "Enter dates horizontally →"

        ws["A8"] = "Instructions:"
        ws["A9"] = "1. Fill class name in B1"
        ws["A10"] = "2. Enter students starting from C3"
        ws["A11"] = "3. Enter class dates starting from C5"

    wb.save(save_path)

if __name__ == "__main__":
    main()