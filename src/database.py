from datetime import datetime
import sqlite3
import json
from typing import List

def cn_name_to_acronym(name):
    # Not implemented; placeholder
    return "AAA"

class Student:
    def __init__(self, name: str, id: int = None, info: str = None, schedule: dict[datetime:int] = None):
        self.name = name
        self.acronym = cn_name_to_acronym(name)
        self.id = id
        self.info = info
        self.schedule = schedule if schedule is not None else {}

class Classw:
    def __init__(self, name, classroom: str = None, dates: set[datetime] = None, color: str = "#C3BE32"):
        self.name = name
        self.classroom = classroom
        self.dates = dates if dates is not None else set()
        self.color = color

class Database:
    def __init__(self, db_path: str = ":memory:", classes: set[Classw] = None, students: set[Student] = None):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row  # for dict-like access
        self.cursor = self.conn.cursor()
        self._create_tables()

        if classes is not None:
            for cls in classes:
                self.add_class(cls)

        if students is not None:
            for stu in students:
                self.add_student(stu)

    def _create_tables(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                acronym TEXT,
                info TEXT,
                schedule TEXT
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS classes (
                name TEXT PRIMARY KEY,
                classroom TEXT,
                dates TEXT,
                color TEXT
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS student_classes (
                student_id INTEGER,
                class_name TEXT,
                PRIMARY KEY (student_id, class_name),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY (class_name) REFERENCES classes(name) ON DELETE CASCADE
            )
        ''')
        self.conn.commit()

    def _student_from_row(self, row):
        schedule = json.loads(row['schedule']) if row['schedule'] else {}
        schedule_obj = {}
        for dt_str, val in schedule.items():
            schedule_obj[datetime.fromisoformat(dt_str)] = val
        return Student(
            name=row['name'],
            id=row['id'],
            info=row['info'],
            schedule=schedule_obj
        )

    def _class_from_row(self, row):
        dates = json.loads(row['dates']) if row['dates'] else []
        dates_set = {datetime.fromisoformat(d) for d in dates}
        return Classw(
            name=row['name'],
            classroom=row['classroom'],
            dates=dates_set,
            color=row['color']
        )

    def _student_to_row(self, student):
        schedule_json = json.dumps(
            {dt.isoformat(): val for dt, val in student.schedule.items()}
        )
        return {
            'id': student.id,
            'name': student.name,
            'acronym': student.acronym,
            'info': student.info,
            'schedule': schedule_json
        }

    def _class_to_row(self, classw):
        dates_json = json.dumps([dt.isoformat() for dt in classw.dates])
        return {
            'name': classw.name,
            'classroom': classw.classroom,
            'dates': dates_json,
            'color': classw.color
        }

    # ----------------------------------------------------------------------
    # Public methods
    # ----------------------------------------------------------------------
    def add_class(self, classw: Classw):
        try:
            row = self._class_to_row(classw)
            self.cursor.execute('''
                INSERT INTO classes (name, classroom, dates, color)
                VALUES (:name, :classroom, :dates, :color)
            ''', row)
            self.conn.commit()
        except sqlite3.IntegrityError:
            raise Exception(f"Class {classw.name} already exists")

    def add_student(self, student: Student):
        try:
            row = self._student_to_row(student)
            if row['id'] is None:
                self.cursor.execute('''
                    INSERT INTO students (name, acronym, info, schedule)
                    VALUES (:name, :acronym, :info, :schedule)
                ''', row)
                student.id = self.cursor.lastrowid
            else:
                self.cursor.execute('''
                    INSERT INTO students (id, name, acronym, info, schedule)
                    VALUES (:id, :name, :acronym, :info, :schedule)
                ''', row)
            self.conn.commit()
        except sqlite3.IntegrityError:
            raise Exception(f"Student {student.id} already exists")

    def assign_class(self, student: Student | int, classw: Classw | str):
        if isinstance(student, int):
            student = self.get_student(student)
        if isinstance(classw, str):
            classw = self.get_class(classw)
        try:
            self.cursor.execute('''
                INSERT INTO student_classes (student_id, class_name)
                VALUES (?, ?)
            ''', (student.id, classw.name))
            self.conn.commit()
        except sqlite3.IntegrityError:
            raise Exception(f"Student {student.id} already assigned to class {classw.name}")

    def unassign_class(self, student: Student | int, classw: Classw | str):
        if isinstance(student, int):
            student = self.get_student(student)
        if isinstance(classw, str):
            classw = self.get_class(classw)
        self.cursor.execute('''
            DELETE FROM student_classes
            WHERE student_id = ? AND class_name = ?
        ''', (student.id, classw.name))
        if self.cursor.rowcount == 0:
            raise Exception(f"Student {student.id} was not assigned to class {classw.name}")
        self.conn.commit()

    def get_student(self, student_id: int) -> Student:
        self.cursor.execute('SELECT * FROM students WHERE id = ?', (student_id,))
        row = self.cursor.fetchone()
        if row is None:
            raise Exception(f"Student {student_id} not found")
        return self._student_from_row(row)

    def get_class(self, class_name: str) -> Classw:
        self.cursor.execute('SELECT * FROM classes WHERE name = ?', (class_name,))
        row = self.cursor.fetchone()
        if row is None:
            raise Exception(f"Class {class_name} not found")
        return self._class_from_row(row)

    def get_students(self, student_ids=None, names=None, acronyms=None, classes=None):
        #if student_ids is None and names is None and acronyms is None and classes is None:
        #    raise ValueError("At least one filter must be provided")
        
        query = "SELECT * FROM students WHERE 1=1"
        params = []
        
        if student_ids:
            if not isinstance(student_ids, list):
                student_ids = [student_ids]
            query += f" AND id IN ({','.join(['?']*len(student_ids))})"
            params.extend(student_ids)
        
        if names:
            if not isinstance(names, list):
                names = [names]
            query += f" AND name IN ({','.join(['?']*len(names))})"
            params.extend(names)
        
        if acronyms:
            if not isinstance(acronyms, list):
                acronyms = [acronyms]
            query += f" AND acronym IN ({','.join(['?']*len(acronyms))})"
            params.extend(acronyms)
        
        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        students = [self._student_from_row(row) for row in rows]
        
        if classes:
            if not isinstance(classes, list):
                classes = [classes]
            class_names = [c.name if hasattr(c, 'name') else c for c in classes]
            placeholders = ','.join(['?']*len(class_names))
            self.cursor.execute(f"""
                SELECT student_id FROM student_classes
                WHERE class_name IN ({placeholders})
            """, class_names)
            assigned_ids = {row[0] for row in self.cursor.fetchall()}
            students = [s for s in students if s.id in assigned_ids]
        
        return students

    def get_classes(self, class_names=None, classroom=None, dates=None, colors=None):
        #if class_names is None and classroom is None and dates is None and colors is None:
        #    raise ValueError("At least one filter must be provided")
        
        query = "SELECT * FROM classes WHERE 1=1"
        params = []
        
        if class_names:
            if not isinstance(class_names, list):
                class_names = [class_names]
            query += f" AND name IN ({','.join(['?']*len(class_names))})"
            params.extend(class_names)
        
        if classroom:
            if not isinstance(classroom, list):
                classroom = [classroom]
            query += f" AND classroom IN ({','.join(['?']*len(classroom))})"
            params.extend(classroom)
        
        if colors:
            if not isinstance(colors, list):
                colors = [colors]
            query += f" AND color IN ({','.join(['?']*len(colors))})"
            params.extend(colors)
        
        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        classes = [self._class_from_row(row) for row in rows]
        
        if dates:
            if not isinstance(dates, list):
                dates = [dates]
            date_set = set(dates)
            classes = [c for c in classes if c.dates & date_set]
        
        return classes