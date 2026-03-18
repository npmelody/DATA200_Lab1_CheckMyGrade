# CheckMyGrade Application
# Console-based student grade evaluation system using OOP and data structures.

import base64
import csv
import os
import statistics
import time

from hashingLinear_wc import HashTable


# ── Model Classes ─────────────────────────────────────────────────────────────

class Person:
    def __init__(self, first_name, last_name, email_address):
        self.first_name = first_name
        self.last_name = last_name
        self.email_address = email_address

    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Student(Person):
    def __init__(self, first_name, last_name, email_address, course_id, grade, mark):
        super().__init__(first_name, last_name, email_address)
        self.course_id = course_id
        self.grade = grade
        self.mark = float(mark) if mark != "" else 0.0

    def __repr__(self):
        return (f"Student({self.full_name()}, Email: {self.email_address}, "
                f"Course: {self.course_id}, Grade: {self.grade}, Mark: {self.mark})")


class Course:
    def __init__(self, course_id, credits, course_name):
        self.course_id = course_id
        self.credits = credits
        self.course_name = course_name

    def __repr__(self):
        return f"Course({self.course_id}, {self.course_name}, Credits: {self.credits})"


class Professor(Person):
    def __init__(self, first_name, last_name, email_address, rank, course_id):
        super().__init__(first_name, last_name, email_address)
        self.rank = rank
        self.course_id = course_id

    def __repr__(self):
        return f"Professor({self.full_name()}, {self.email_address}, Rank: {self.rank}, Course: {self.course_id})"


class Grade:
    def __init__(self, grade_id, grade, marks_range):
        self.grade_id = grade_id
        self.grade = grade
        self.marks_range = marks_range

    def __repr__(self):
        return f"Grade({self.grade_id}, {self.grade}, Range: {self.marks_range})"


class LoginUser:
    def __init__(self, email_id, password):
        self.email_id = email_id
        self.password = password
        self.is_logged_in = False

    def __repr__(self):
        return f"LoginUser({self.email_id})"


# ── File Paths ────────────────────────────────────────────────────────────────

_DATA_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE   = os.path.join(_DATA_DIR, "students.csv")
COURSES_FILE    = os.path.join(_DATA_DIR, "courses.csv")
PROFESSORS_FILE = os.path.join(_DATA_DIR, "professors.csv")
LOGIN_FILE      = os.path.join(_DATA_DIR, "logins.csv")


# ── Manager Classes ───────────────────────────────────────────────────────────

class Students:
    """
    Manages student records using an array.
    All changes are persisted to students.csv.
    """
    HEADERS = ["first_name", "last_name", "email_address", "course_id", "grade", "mark"]

    def __init__(self):
        self._list = []
        self.read_from_file()

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def add_new_student(self, first_name, last_name, email_address, course_id, grade, mark):
        if not email_address or not course_id:
            print("Error: email_address and course_id must not be empty.")
            return
        for s in self._list:
            if s.email_address == email_address and s.course_id == course_id:
                print(f"Error: Student {email_address} is already enrolled in {course_id}.")
                return
        student = Student(first_name, last_name, email_address, course_id, grade, mark)
        self._list.append(student)
        self.write_to_file()
        print(f"Student {student.full_name()} added.")

    def delete_new_student(self):
        if not self._list:
            print("No students to delete.")
            return
        removed = self._list.pop()
        self.write_to_file()
        print(f"Student {removed.full_name()} deleted.")

    def update_student_record(self, email_address, first_name=None, last_name=None,
                               course_id=None, grade=None, mark=None):
        for student in self._list:
            if student.email_address == email_address:
                if first_name  is not None: student.first_name = first_name
                if last_name   is not None: student.last_name  = last_name
                if course_id   is not None: student.course_id  = course_id
                if grade       is not None: student.grade      = grade
                if mark        is not None: student.mark       = float(mark)
                self.write_to_file()
                print(f"Record updated for {student.full_name()}.")
                return
        print("Student not found.")

    def display_records(self):
        records = self._list
        if not records:
            print("No student records found.")
            return
        print(f"\n{'Name':<25} {'Email':<32} {'Course':<12} {'Grade':<8} {'Mark'}")
        print("-" * 90)
        for s in records:
            print(f"{s.full_name():<25} {s.email_address:<32} {s.course_id:<12} {s.grade:<8} {s.mark}")

    # ── Search ────────────────────────────────────────────────────────────────

    def search_by_email(self, email_address):
        """Linear search through array with elapsed time printed."""
        start  = time.perf_counter()
        result = None
        for s in self._list:
            if s.email_address == email_address:
                result = s
                break
        elapsed = time.perf_counter() - start
        print(f"\nFound: {result}" if result else "Student not found.")
        print(f"Search time: {elapsed:.8f} seconds")
        return result

    def search_by_name(self, first_name, last_name):
        """Linear search through array with elapsed time printed."""
        start  = time.perf_counter()
        result = None
        for s in self._list:
            if s.first_name.lower() == first_name.lower() and s.last_name.lower() == last_name.lower():
                result = s
                break
        elapsed = time.perf_counter() - start
        print(f"\nFound: {result}" if result else "Student not found.")
        print(f"Search time: {elapsed:.8f} seconds")
        return result

    # ── Sorting (merge sort) ──────────────────────────────────────────────────

    def sort_by_name(self):
        self._list.sort(key=lambda s: s.full_name().lower())
        print("Records sorted by name.")
        self.display_records()

    def sort_by_mark_desc(self):
        self._list.sort(key=lambda s: s.mark, reverse=True)
        print("Records sorted by mark (descending).")
        self.display_records()

    def sort_by_mark_asc(self):
        self._list.sort(key=lambda s: s.mark)
        print("Records sorted by mark (ascending).")
        self.display_records()

    def sort_by_email_asc(self):
        self._list.sort(key=lambda s: s.email_address.lower())
        print("Records sorted by email (ascending).")
        self.display_records()

    def sort_by_email_desc(self):
        self._list.sort(key=lambda s: s.email_address.lower(), reverse=True)
        print("Records sorted by email (descending).")
        self.display_records()

    # ── Statistics ────────────────────────────────────────────────────────────

    def average_mark(self, course_id):
        marks = [s.mark for s in self._list if s.course_id == course_id]
        if not marks:
            print(f"No students found for course {course_id}.")
            return None
        avg = sum(marks) / len(marks)
        print(f"Average mark for {course_id}: {avg:.2f}")
        return avg

    def median_mark(self, course_id):
        marks = sorted(s.mark for s in self._list if s.course_id == course_id)
        if not marks:
            print(f"No students found for course {course_id}.")
            return None
        med = statistics.median(marks)
        print(f"Median mark for {course_id}: {med:.2f}")
        return med

    # ── Reports ───────────────────────────────────────────────────────────────

    def report_by_course(self, course_id):
        print(f"\n--- Grade Report: Course {course_id} ---")
        found = False
        for s in self._list:
            if s.course_id == course_id:
                print(f"  {s.full_name():<25} Grade: {s.grade:<6} Mark: {s.mark}")
                found = True
        if not found:
            print("  No records found.")

    def report_by_student(self, email_address):
        print(f"\n--- Grade Report: {email_address} ---")
        found = False
        for s in self._list:
            if s.email_address == email_address:
                print(f"  Course: {s.course_id:<12} Grade: {s.grade:<6} Mark: {s.mark}")
                found = True
        if not found:
            print("  No records found.")

    def check_my_grades(self, first_name, last_name):
        print(f"\nGrades for {first_name} {last_name}:")
        for s in self._list:
            if s.first_name == first_name and s.last_name == last_name:
                print(f"  {s.course_id}: {s.grade}")

    def check_my_marks(self, first_name, last_name):
        print(f"\nMarks for {first_name} {last_name}:")
        for s in self._list:
            if s.first_name == first_name and s.last_name == last_name:
                print(f"  {s.course_id}: {s.mark}")

    # ── File I/O ──────────────────────────────────────────────────────────────

    def read_from_file(self):
        if not os.path.exists(STUDENTS_FILE):
            return
        with open(STUDENTS_FILE, newline="") as f:
            for row in csv.DictReader(f):
                s = Student(row["first_name"], row["last_name"], row["email_address"],
                            row["course_id"], row["grade"], row["mark"])
                self._list.append(s)

    def write_to_file(self):
        with open(STUDENTS_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.HEADERS, quoting=csv.QUOTE_ALL)
            writer.writeheader()
            for s in self._list:
                writer.writerow({
                    "first_name": s.first_name, "last_name": s.last_name,
                    "email_address": s.email_address, "course_id": s.course_id,
                    "grade": s.grade, "mark": s.mark,
                })


class Courses:
    """
    Manages courses using an array and a
    HashTable (O(1) course_id lookup).
    Persists to courses.csv.
    """
    HEADERS = ["course_id", "credits", "course_name"]

    def __init__(self):
        self.courses = []
        self._hash_table = HashTable(50)
        self.read_from_file()

    def display_courses(self):
        if not self.courses:
            print("No courses found.")
            return
        print(f"\n{'Course ID':<15} {'Credits':<10} {'Course Name'}")
        print("-" * 50)
        for c in self.courses:
            print(f"{c.course_id:<15} {c.credits:<10} {c.course_name}")

    def add_new_course(self, course_id, credits, course_name):
        if not course_id:
            print("Error: course_id must not be empty.")
            return
        if course_id in self._hash_table:
            print(f"Error: Course {course_id} already exists.")
            return
        self.courses.append(Course(course_id, credits, course_name))
        self._hash_table.insert(course_id, self.courses[-1])
        self.write_to_file()
        print(f"Course {course_id} added.")

    def delete_new_course(self):
        if not self.courses:
            print("No courses to delete.")
            return
        c = self.courses.pop()
        self._hash_table.remove(c.course_id)
        self.write_to_file()
        print(f"Course {c.course_id} deleted.")

    def modify_course(self, course_id, credits=None, course_name=None):
        for c in self.courses:
            if c.course_id == course_id:
                if credits     is not None: c.credits     = credits
                if course_name is not None: c.course_name = course_name
                self.write_to_file()
                print(f"Course {course_id} updated.")
                return
        print("Course not found.")

    def sort_by_course_id(self):
        self.courses.sort(key=lambda c: c.course_id.lower())
        print("Courses sorted by course ID (ascending).")
        self.display_courses()

    def get_course(self, course_id):
        """O(1) average lookup via HashTable."""
        try:
            return self._hash_table.search(course_id)
        except KeyError:
            return None

    def read_from_file(self):
        if not os.path.exists(COURSES_FILE):
            return
        with open(COURSES_FILE, newline="") as f:
            for row in csv.DictReader(f):
                c = Course(row["course_id"], row["credits"], row["course_name"])
                self.courses.append(c)
                self._hash_table.insert(c.course_id, c)

    def write_to_file(self):
        with open(COURSES_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.HEADERS, quoting=csv.QUOTE_ALL)
            writer.writeheader()
            for c in self.courses:
                writer.writerow({"course_id": c.course_id, "credits": c.credits,
                                 "course_name": c.course_name})


class Professors:
    """Manages professors; persists to professors.csv."""
    HEADERS = ["first_name", "last_name", "email_address", "rank", "course_id"]

    def __init__(self):
        self.professors = []
        self.read_from_file()

    def professors_details(self):
        if not self.professors:
            print("No professors found.")
            return
        print(f"\n{'Name':<25} {'Email':<32} {'Rank':<15} {'Course ID'}")
        print("-" * 85)
        for p in self.professors:
            print(f"{p.full_name():<25} {p.email_address:<32} {p.rank:<15} {p.course_id}")

    def add_new_professor(self, first_name, last_name, email_address, rank, course_id):
        if not email_address:
            print("Error: email_address must not be empty.")
            return
        for p in self.professors:
            if p.email_address == email_address:
                print(f"Error: Professor with email {email_address} already exists.")
                return
        self.professors.append(Professor(first_name, last_name, email_address, rank, course_id))
        self.write_to_file()
        print(f"Professor {first_name} {last_name} added.")

    def delete_professor(self, name):
        for p in self.professors:
            if p.full_name() == name:
                self.professors.remove(p)
                self.write_to_file()
                print(f"Professor {name} deleted.")
                return
        print("Professor not found.")

    def modify_professor_details(self, name, new_first_name=None, new_last_name=None,
                                   new_email_address=None, new_rank=None, new_course_id=None):
        for p in self.professors:
            if p.full_name() == name:
                if new_first_name    is not None: p.first_name    = new_first_name
                if new_last_name     is not None: p.last_name     = new_last_name
                if new_email_address is not None: p.email_address = new_email_address
                if new_rank          is not None: p.rank          = new_rank
                if new_course_id     is not None: p.course_id     = new_course_id
                self.write_to_file()
                print("Professor record updated.")
                return
        print("Professor not found.")

    def sort_by_email_address(self):
        self.professors.sort(key=lambda p: p.email_address.lower())
        print("Professors sorted by email address (ascending).")
        self.professors_details()

    def show_course_details_by_professor(self, name, courses):
        print(f"\nCourses associated with professor: {name}")
        for c in courses.courses:
            print(f"  {c.course_id:<15} {c.course_name} ({c.credits} credits)")

    def report_by_professor(self, professor_name, students):
        professor = next((p for p in self.professors if p.full_name() == professor_name), None)
        if not professor:
            print("Professor not found.")
            return
        print(f"\n--- Grade Report: Professor {professor_name} (Course: {professor.course_id}) ---")
        students.report_by_course(professor.course_id)

    def read_from_file(self):
        if not os.path.exists(PROFESSORS_FILE):
            return
        with open(PROFESSORS_FILE, newline="") as f:
            for row in csv.DictReader(f):
                self.professors.append(Professor(row["first_name"], row["last_name"],
                                                 row["email_address"], row["rank"],
                                                 row["course_id"]))

    def write_to_file(self):
        with open(PROFESSORS_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.HEADERS, quoting=csv.QUOTE_ALL)
            writer.writeheader()
            for p in self.professors:
                writer.writerow({"first_name": p.first_name, "last_name": p.last_name,
                                 "email_address": p.email_address,
                                 "rank": p.rank, "course_id": p.course_id})


class Grades:
    """Grade scale reference table — pre-populated with standard letter grades."""

    def __init__(self):
        self.grades = [
            Grade("A", "A", "90-100"),
            Grade("B", "B", "80-89"),
            Grade("C", "C", "70-79"),
            Grade("D", "D", "60-69"),
            Grade("F", "F", "0-59"),
        ]

    def display_grade_report(self):
        print(f"\n{'Grade ID':<10} {'Grade':<8} {'Marks Range'}")
        print("-" * 35)
        for g in self.grades:
            print(f"{g.grade_id:<10} {g.grade:<8} {g.marks_range}")

    def add_grade(self, grade_id, grade, marks_range):
        self.grades.append(Grade(grade_id, grade, marks_range))
        print(f"Grade {grade_id} added.")

    def delete_grade(self, grade_id):
        for g in self.grades:
            if g.grade_id == grade_id:
                self.grades.remove(g)
                print(f"Grade {grade_id} deleted.")
                return
        print("Grade not found.")

    def modify_grade(self, grade_id, new_grade=None, new_marks_range=None):
        for g in self.grades:
            if g.grade_id == grade_id:
                if new_grade       is not None: g.grade       = new_grade
                if new_marks_range is not None: g.marks_range = new_marks_range
                print(f"Grade {grade_id} updated.")
                return
        print("Grade not found.")

    def get_grade_for_mark(self, mark):
        """Derive letter grade from a numeric mark."""
        m = float(mark)
        if   m >= 90: return "A"
        elif m >= 80: return "B"
        elif m >= 70: return "C"
        elif m >= 60: return "D"
        else:         return "F"


class LoginUsers:
    """
    Manages user accounts, persists to logins.csv.
    Passwords are Base64-encoded.
    """
    HEADERS = ["email_id", "password"]

    def __init__(self):
        self.login_users  = []
        self._current_user = None
        self.read_from_file()

    def register(self, email_id, password):
        for u in self.login_users:
            if u.email_id == email_id:
                print("User already exists.")
                return
        user = LoginUser(email_id, self.encrypt_password(password))
        self.login_users.append(user)
        self.write_to_file()
        print(f"User {email_id} registered.")

    def login(self, email_id, password):
        for user in self.login_users:
            if user.email_id == email_id and self.decrypt_password(user.password) == password:
                user.is_logged_in  = True
                self._current_user = user
                print(f"Login successful for: {email_id}")
                return True
        print("Invalid email or password.")
        return False

    def logout(self, email_id):
        for user in self.login_users:
            if user.email_id == email_id:
                user.is_logged_in  = False
                self._current_user = None
                print(f"Logged out: {email_id}")
                return
        print("User not found.")

    def change_password(self, email_id, old_password, new_password):
        for user in self.login_users:
            if user.email_id == email_id and self.decrypt_password(user.password) == old_password:
                user.password = self.encrypt_password(new_password)
                self.write_to_file()
                print("Password changed successfully.")
                return
        print("Invalid email or password.")

    def is_logged_in(self):
        return self._current_user is not None

    def current_user(self):
        return self._current_user

    def encrypt_password(self, password):
        return base64.b64encode(password.encode()).decode()

    def decrypt_password(self, encoded):
        try:
            return base64.b64decode(encoded.encode()).decode()
        except Exception:
            return encoded

    def read_from_file(self):
        if not os.path.exists(LOGIN_FILE):
            return
        with open(LOGIN_FILE, newline="") as f:
            for row in csv.DictReader(f):
                self.login_users.append(LoginUser(row["email_id"], row["password"]))

    def write_to_file(self):
        with open(LOGIN_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.HEADERS, quoting=csv.QUOTE_ALL)
            writer.writeheader()
            for u in self.login_users:
                writer.writerow({"email_id": u.email_id, "password": u.password})


# ── CheckMyGrade Application ──────────────────────────────────────────────────────────

class CheckMyGrade:
    """
    Console-driven entry point for the CheckMyGrade application.
    Composes all manager classes and presents a menu-driven interface.
    """

    def __init__(self):
        self.students    = Students()
        self.courses     = Courses()
        self.professors  = Professors()
        self.grades      = Grades()
        self.login_users = LoginUsers()

    # ── Auth guard ────────────────────────────────────────────────────────────

    def _require_login(self):
        if not self.login_users.is_logged_in():
            print("Please log in first (Main Menu → 1. Account).")
            return False
        return True

    # ── Sub-menus ─────────────────────────────────────────────────────────────

    def _student_menu(self):
        while True:
            print("\n--- Student Management ---")
            print(" 1. Display all students")
            print(" 2. Add student")
            print(" 3. Delete student")
            print(" 4. Update student record")
            print(" 5. Search by email")
            print(" 6. Search by name")
            print(" 7. Sort by name")
            print(" 8. Sort by mark (descending)")
            print(" 9. Sort by mark (ascending)")
            print("10. Sort by email (ascending)")
            print("11. Sort by email (descending)")
            print("12. Check grades for student")
            print("13. Check marks for student")
            print(" 0. Back")
            choice = input("Choice: ").strip()
            if choice == "1":
                self.students.display_records()
            elif choice == "2":
                fn    = input("First name: ").strip()
                ln    = input("Last name: ").strip()
                email = input("Email: ").strip()
                cid   = input("Course ID: ").strip()
                mark  = input("Mark (0-100): ").strip()
                grade = self.grades.get_grade_for_mark(mark)
                self.students.add_new_student(fn, ln, email, cid, grade, mark)
            elif choice == "3":
                self.students.delete_new_student()
            elif choice == "4":
                email = input("Email of student to update: ").strip()
                fn    = input("New first name  (blank to skip): ").strip() or None
                ln    = input("New last name   (blank to skip): ").strip() or None
                cid   = input("New course ID   (blank to skip): ").strip() or None
                mark  = input("New mark        (blank to skip): ").strip() or None
                grade = self.grades.get_grade_for_mark(mark) if mark else None
                self.students.update_student_record(email, fn, ln, cid, grade, mark)
            elif choice == "5":
                email = input("Email: ").strip()
                self.students.search_by_email(email)
            elif choice == "6":
                fn = input("First name: ").strip()
                ln = input("Last name: ").strip()
                self.students.search_by_name(fn, ln)
            elif choice == "7":
                self.students.sort_by_name()
            elif choice == "8":
                self.students.sort_by_mark_desc()
            elif choice == "9":
                self.students.sort_by_mark_asc()
            elif choice == "10":
                self.students.sort_by_email_asc()
            elif choice == "11":
                self.students.sort_by_email_desc()
            elif choice == "12":
                fn = input("First name: ").strip()
                ln = input("Last name: ").strip()
                self.students.check_my_grades(fn, ln)
            elif choice == "13":
                fn = input("First name: ").strip()
                ln = input("Last name: ").strip()
                self.students.check_my_marks(fn, ln)
            elif choice == "0":
                break

    def _course_menu(self):
        while True:
            print("\n--- Course Management ---")
            print("1. Display all courses")
            print("2. Add course")
            print("3. Delete course")
            print("4. Modify course")
            print("5. Sort by course ID")
            print("0. Back")
            choice = input("Choice: ").strip()
            if choice == "1":
                self.courses.display_courses()
            elif choice == "2":
                cid     = input("Course ID: ").strip()
                credits = input("Credits: ").strip()
                name    = input("Course name: ").strip()
                self.courses.add_new_course(cid, credits, name)
            elif choice == "3":
                self.courses.delete_new_course()
            elif choice == "4":
                cid     = input("Course ID to modify: ").strip()
                credits = input("New credits      (blank to skip): ").strip() or None
                name    = input("New course name  (blank to skip): ").strip() or None
                self.courses.modify_course(cid, credits, name)
            elif choice == "5":
                self.courses.sort_by_course_id()
            elif choice == "0":
                break

    def _professor_menu(self):
        while True:
            print("\n--- Professor Management ---")
            print("1. Display all professors")
            print("2. Add professor")
            print("3. Delete professor")
            print("4. Modify professor")
            print("5. Show all courses (by professor context)")
            print("6. Sort by email address")
            print("0. Back")
            choice = input("Choice: ").strip()
            if choice == "1":
                self.professors.professors_details()
            elif choice == "2":
                first_name = input("First name: ").strip()
                last_name  = input("Last name: ").strip()
                email      = input("Email: ").strip()
                rank       = input("Rank (e.g. Assistant, Associate, Full): ").strip()
                course_id  = input("Course ID: ").strip()
                self.professors.add_new_professor(first_name, last_name, email, rank, course_id)
            elif choice == "3":
                name = input("Professor full name to delete: ").strip()
                self.professors.delete_professor(name)
            elif choice == "4":
                name           = input("Professor full name to modify: ").strip()
                new_first_name = input("New first name (blank to skip): ").strip() or None
                new_last_name  = input("New last name  (blank to skip): ").strip() or None
                new_email      = input("New email      (blank to skip): ").strip() or None
                new_rank       = input("New rank       (blank to skip): ").strip() or None
                new_course_id  = input("New course ID  (blank to skip): ").strip() or None
                self.professors.modify_professor_details(name, new_first_name, new_last_name,
                                                         new_email, new_rank, new_course_id)
            elif choice == "5":
                name = input("Professor name: ").strip()
                self.professors.show_course_details_by_professor(name, self.courses)
            elif choice == "6":
                self.professors.sort_by_email_address()
            elif choice == "0":
                break

    def _grade_menu(self):
        while True:
            print("\n--- Grade Scale ---")
            print("1. Display grade scale")
            print("2. Add grade entry")
            print("3. Delete grade entry")
            print("4. Modify grade entry")
            print("0. Back")
            choice = input("Choice: ").strip()
            if choice == "1":
                self.grades.display_grade_report()
            elif choice == "2":
                gid   = input("Grade ID: ").strip()
                grade = input("Grade letter: ").strip()
                rng   = input("Marks range (e.g. 90-100): ").strip()
                self.grades.add_grade(gid, grade, rng)
            elif choice == "3":
                gid = input("Grade ID to delete: ").strip()
                self.grades.delete_grade(gid)
            elif choice == "4":
                gid       = input("Grade ID to modify: ").strip()
                new_grade = input("New grade  (blank to skip): ").strip() or None
                new_range = input("New range  (blank to skip): ").strip() or None
                self.grades.modify_grade(gid, new_grade, new_range)
            elif choice == "0":
                break

    def _reports_menu(self):
        while True:
            print("\n--- Reports & Statistics ---")
            print("1. Report by course")
            print("2. Report by student")
            print("3. Report by professor")
            print("4. Average mark for a course")
            print("5. Median mark for a course")
            print("0. Back")
            choice = input("Choice: ").strip()
            if choice == "1":
                cid = input("Course ID: ").strip()
                self.students.report_by_course(cid)
            elif choice == "2":
                email = input("Student email: ").strip()
                self.students.report_by_student(email)
            elif choice == "3":
                name = input("Professor name: ").strip()
                self.professors.report_by_professor(name, self.students)
            elif choice == "4":
                cid = input("Course ID: ").strip()
                self.students.average_mark(cid)
            elif choice == "5":
                cid = input("Course ID: ").strip()
                self.students.median_mark(cid)
            elif choice == "0":
                break

    def _account_menu(self):
        while True:
            print("\n--- Account ---")
            print("1. Login")
            print("2. Register")
            print("3. Logout")
            print("4. Change password")
            print("0. Back")
            choice = input("Choice: ").strip()
            if choice == "1":
                email    = input("Email: ").strip()
                password = input("Password: ").strip()
                self.login_users.login(email, password)
            elif choice == "2":
                email    = input("Email: ").strip()
                password = input("Password: ").strip()
                self.login_users.register(email, password)
            elif choice == "3":
                user = self.login_users.current_user()
                if user:
                    self.login_users.logout(user.email_id)
                else:
                    print("Not currently logged in.")
            elif choice == "4":
                email  = input("Email: ").strip()
                old_pw = input("Current password: ").strip()
                new_pw = input("New password: ").strip()
                self.login_users.change_password(email, old_pw, new_pw)
            elif choice == "0":
                break

    # ── Main loop ─────────────────────────────────────────────────────────────

    def run(self):
        print("=" * 52)
        print("      Welcome to CheckMyGrade Application")
        print("=" * 52)
        while True:
            logged_in = self.login_users.is_logged_in()
            user_label = (f"  Logged in as: {self.login_users.current_user().email_id}"
                          if logged_in else "  Not logged in")
            print(f"\n--- Main Menu --- ({user_label})")
            print("1. Account")
            print("2. Student Management")
            print("3. Course Management")
            print("4. Professor Management")
            print("5. Grade Scale")
            print("6. Reports & Statistics")
            print("0. Exit")
            choice = input("Choice: ").strip()
            if choice == "1":
                self._account_menu()
            elif choice == "2":
                self._student_menu()
            elif choice == "3":
                self._course_menu()
            elif choice == "4":
                self._professor_menu()
            elif choice == "5":
                self._grade_menu()
            elif choice == "6":
                self._reports_menu()
            elif choice == "0":
                print("Goodbye!")
                break


if __name__ == '__main__':
    app = CheckMyGrade()
    app.run()
