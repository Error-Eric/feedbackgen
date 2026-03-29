import sqlite3
import json
from datetime import datetime, timedelta
import random

def generate_sample_db(db_path="feedback.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            acronym TEXT,
            info TEXT,
            schedule TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS classes (
            name TEXT PRIMARY KEY,
            classroom TEXT,
            dates TEXT,
            color TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS student_classes (
            student_id INTEGER,
            class_name TEXT,
            PRIMARY KEY (student_id, class_name),
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (class_name) REFERENCES classes(name) ON DELETE CASCADE
        )
    ''')
    
    # Clear existing data
    cursor.execute('DELETE FROM student_classes')
    cursor.execute('DELETE FROM students')
    cursor.execute('DELETE FROM classes')
    
    students_data = [
        ("张三", "ZS", "Grade 10, top student"),
        ("李四", "LS", "Grade 10, needs attention in math"),
        ("王五", "WW", "Grade 11, excellent in English"),
        ("赵六", "ZL", "Grade 10, average performance"),
        ("陈七", "CQ", "Grade 11, hardworking"),
        ("周八", "ZB", "Grade 10, creative thinker"),
        ("吴九", "WJ", "Grade 11, good at science"),
        ("郑十", "ZS10", "Grade 10, needs improvement"),
    ]
    
    student_ids = []
    for name, acronym, info in students_data:
        cursor.execute('''
            INSERT INTO students (name, acronym, info, schedule)
            VALUES (?, ?, ?, ?)
        ''', (name, acronym, info, "{}"))
        student_ids.append(cursor.lastrowid)
    
    start_date = datetime(2025, 3, 1)
    
    # Generate dates for each class (avoid duplicates)
    math_dates = {start_date + timedelta(days=i*7) for i in range(4)}
    math_dates.update({start_date + timedelta(days=i*7+2) for i in range(4)})
    
    english_dates = {start_date + timedelta(days=i*7+1) for i in range(4)}
    english_dates.update({start_date + timedelta(days=i*7+3) for i in range(4)})
    
    physics_dates = {start_date + timedelta(days=i*7+4) for i in range(4)}
    physics_dates.update({start_date + timedelta(days=i*7+5) for i in range(4)})
    
    chemistry_dates = {start_date + timedelta(days=i*7+2) for i in range(3)}
    chemistry_dates.update({start_date + timedelta(days=i*7+4) for i in range(3)})
    
    history_dates = {start_date + timedelta(days=i*7+1) for i in range(3)}
    history_dates.update({start_date + timedelta(days=i*7+3) for i in range(3)})
    
    classes_data = [
        ("Math 101", "Room A101", math_dates, "#C3BE32"),
        ("English 202", "Room B202", english_dates, "#4CAF50"),
        ("Physics 301", "Room C303", physics_dates, "#2196F3"),
        ("Chemistry 201", "Room D204", chemistry_dates, "#FF9800"),
        ("History 150", "Room E105", history_dates, "#9C27B0"),
    ]
    
    for name, classroom, dates, color in classes_data:
        dates_json = json.dumps([dt.isoformat() for dt in dates])
        try:
            cursor.execute('''
                INSERT INTO classes (name, classroom, dates, color)
                VALUES (?, ?, ?, ?)
            ''', (name, classroom, dates_json, color))
        except sqlite3.IntegrityError:
            cursor.execute('''
                UPDATE classes 
                SET classroom = ?, dates = ?, color = ?
                WHERE name = ?
            ''', (classroom, dates_json, color, name))
    
    assignments = [
        (1, "Math 101"), (2, "Math 101"), (3, "Math 101"), (4, "Math 101"),
        (5, "Math 101"), (6, "Math 101"), (7, "Math 101"), (8, "Math 101"),
        (1, "English 202"), (2, "English 202"), (3, "English 202"), (4, "English 202"),
        (5, "Physics 301"), (6, "Physics 301"), (7, "Physics 301"), (8, "Physics 301"),
        (1, "Chemistry 201"), (3, "Chemistry 201"), (5, "Chemistry 201"), (7, "Chemistry 201"),
        (2, "History 150"), (4, "History 150"), (6, "History 150"), (8, "History 150"),
    ]
    
    for student_id, class_name in assignments:
        cursor.execute('''
            INSERT OR IGNORE INTO student_classes (student_id, class_name)
            VALUES (?, ?)
        ''', (student_id, class_name))
    
    conn.commit()
    
    print("Sample database generated successfully!")
    print("\nClasses:")
    cursor.execute("SELECT name, classroom FROM classes")
    for row in cursor.fetchall():
        dates_count = len(json.loads(cursor.execute("SELECT dates FROM classes WHERE name = ?", (row[0],)).fetchone()[0]))
        print(f"  - {row[0]} ({row[1]}) - {dates_count} class dates")
    
    print("\nStudents:")
    cursor.execute("SELECT name, info FROM students")
    for row in cursor.fetchall():
        print(f"  - {row[0]}: {row[1]}")
    
    print("\nAssignments:")
    cursor.execute("""
        SELECT s.name, c.name 
        FROM students s 
        JOIN student_classes sc ON s.id = sc.student_id 
        JOIN classes c ON sc.class_name = c.name
        ORDER BY c.name, s.name
    """)
    current_class = None
    for student, class_name in cursor.fetchall():
        if current_class != class_name:
            if current_class:
                print()
            print(f"  {class_name}:")
            current_class = class_name
        print(f"    - {student}")
    
    conn.close()
    return db_path

def add_feedback_table(db_path="feedback.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_name TEXT NOT NULL,
            date TEXT NOT NULL,
            student_name TEXT NOT NULL,
            row_label TEXT NOT NULL,
            value TEXT,
            format_info TEXT,
            FOREIGN KEY (class_name) REFERENCES classes(name) ON DELETE CASCADE
        )
    ''')
    
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_feedback_lookup 
        ON feedback(class_name, date, student_name, row_label)
    ''')
    
    conn.commit()
    conn.close()
    print("\nFeedback table added to database")

if __name__ == "__main__":
    import os
    if os.path.exists("feedback.db"):
        os.remove("feedback.db")
    db_path = generate_sample_db("feedback.db")
    add_feedback_table(db_path)
    print(f"\nDatabase saved to: {db_path}")