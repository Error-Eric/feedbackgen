import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import Database, Student, Classw
#import sqlite3
#import json

class FeedbackApp:
    ROW_LABELS = ["日期","时间","学生","作业情况","08:30-10:00","10:15-11:45","13:00-14:30","14:45-16:15","16:30-18:00","18:45-20:15"]

    def __init__(self, parent_widget, db_path="feedback.db"):
        self.db = Database(db_path)
        self.parent = parent_widget
        self.feedback_data = {}
        self.current_class = None
        self.current_date = None
        self.tree = None
        self.setup_ui()
        self.load_classes_and_dates()

    def setup_ui(self):
        paned = ttk.PanedWindow(self.parent, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=4)
        right_frame = ttk.Frame(paned, width=200)
        paned.add(right_frame, weight=1)
        right_frame.pack_propagate(False)
        self.setup_left_panel(left_frame)
        self.setup_right_panel(right_frame)

    def setup_left_panel(self, parent):
        control_frame = ttk.Frame(parent)
        control_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Label(control_frame, text="Class:").grid(row=0, column=0, padx=5)
        self.class_var = tk.StringVar()
        self.class_combo = ttk.Combobox(control_frame, textvariable=self.class_var, state="readonly")
        self.class_combo.grid(row=0, column=1, padx=5)
        self.class_combo.bind("<<ComboboxSelected>>", self.on_class_selected)
        ttk.Label(control_frame, text="Date:").grid(row=0, column=2, padx=5)
        self.date_var = tk.StringVar()
        self.date_combo = ttk.Combobox(control_frame, textvariable=self.date_var, state="readonly")
        self.date_combo.grid(row=0, column=3, padx=5)
        self.date_combo.bind("<<ComboboxSelected>>", self.on_date_selected)
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        v_scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL)
        h_scroll = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        self.tree = ttk.Treeview(table_frame, yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        v_scroll.config(command=self.tree.yview)
        h_scroll.config(command=self.tree.xview)
        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        h_scroll.grid(row=1, column=0, sticky="ew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        self.tree.bind("<Double-1>", self.on_cell_double_click)

    def setup_right_panel(self, parent):
        ttk.Label(parent, text="Format Tools", font=("Arial", 12, "bold")).pack(pady=10)
        ttk.Button(parent, text="Bold", command=lambda: self.apply_format("bold")).pack(fill=tk.X, padx=10, pady=5)
        ttk.Button(parent, text="Italic", command=lambda: self.apply_format("italic")).pack(fill=tk.X, padx=10, pady=5)
        ttk.Button(parent, text="Color", command=lambda: self.apply_format("color")).pack(fill=tk.X, padx=10, pady=5)
        ttk.Button(parent, text="Save Feedback", command=self.save_feedback).pack(fill=tk.X, padx=10, pady=20)
        ttk.Button(parent, text="Refresh", command=self.refresh_table).pack(fill=tk.X, padx=10, pady=5)

    def load_classes_and_dates(self):
        try:
            classes = self.db.get_classes()
            class_names = [c.name for c in classes]
            self.class_combo['values'] = class_names
            if class_names:
                self.class_combo.current(0)
                self.on_class_selected()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load classes: {e}")

    def on_class_selected(self, event=None):
        class_name = self.class_var.get()
        if not class_name:
            return
        self.current_class = self.db.get_class(class_name)
        dates = sorted(self.current_class.dates)
        date_strs = [d.strftime("%Y-%m-%d") for d in dates]
        self.date_combo['values'] = date_strs
        if date_strs:
            self.date_combo.current(0)
            self.on_date_selected()

    def on_date_selected(self, event=None):
        if not self.current_class or not self.date_var.get():
            return
        self.current_date = datetime.strptime(self.date_var.get(), "%Y-%m-%d")
        self.refresh_table()

    def refresh_table(self):
        if not self.current_class or not self.current_date:
            return
        students = self.db.get_students(classes=[self.current_class])
        if not students:
            self.tree.delete(*self.tree.get_children())
            return
        columns = ["label"] + [s.name for s in students]
        self.tree['columns'] = columns
        self.tree.column("#0", width=0, stretch=False)
        self.tree.heading("#0", text="")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")
        self.tree.delete(*self.tree.get_children())
        for idx, label in enumerate(self.ROW_LABELS):
            row_values = [label]
            for student in students:
                key = (self.current_class.name, self.current_date.isoformat(), student.name, label)
                value = self.feedback_data.get(key, "")
                row_values.append(value)
            self.tree.insert("", tk.END, iid=str(idx), values=row_values)

    def on_cell_double_click(self, event):
        region = self.tree.identify_region(event.x, event.y)
        if region != "cell":
            return
        column = self.tree.identify_column(event.x)
        row_id = self.tree.identify_row(event.y)
        if not row_id or column == "#0" or column == "1":
            return
        col_index = int(column.replace("#", "")) - 1
        row_index = int(row_id)
        if col_index < 1:
            return
        x, y, width, height = self.tree.bbox(row_id, column)
        value = self.tree.item(row_id, "values")[col_index]
        entry = tk.Entry(self.tree, borderwidth=1, relief="solid")
        entry.place(x=x, y=y, width=width, height=height)
        entry.insert(0, value)
        entry.focus_set()
        def save_edit(event=None):
            new_val = entry.get()
            entry.destroy()
            current_values = list(self.tree.item(row_id, "values"))
            current_values[col_index] = new_val
            self.tree.item(row_id, values=current_values)
            label = self.ROW_LABELS[row_index]
            student_name = self.tree["columns"][col_index]
            key = (self.current_class.name, self.current_date.isoformat(), student_name, label)
            self.feedback_data[key] = new_val
        entry.bind("<Return>", save_edit)
        entry.bind("<FocusOut>", lambda e: entry.destroy())

    def apply_format(self, format_type):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Info", "No cell selected")
            return
        # Placeholder for future format implementation
        print(f"Apply {format_type} to {selected}")

    def save_feedback(self):
        try:
            # Placeholder: save feedback_data to database (could add a feedback table later)
            messagebox.showinfo("Saved", "Feedback saved (demo)")
        except Exception as e:
            messagebox.showerror("Error", f"Save failed: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Feedback Form")
    root.geometry("1200x700")
    app = FeedbackApp(root)
    root.mainloop()