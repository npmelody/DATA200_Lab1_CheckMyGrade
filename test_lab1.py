# Unit Tests for the CheckMyGrade Application
# Covers: Student CRUD (1000+ records), CSV persistence, search timing,
#         sort timing (mark / email_address), Course CRUD, Professor CRUD.

import csv
import os
import random
import string
import sys
import time
import unittest


_LAB_DIR = os.path.dirname(os.path.abspath(__file__))
if _LAB_DIR not in sys.path:
    sys.path.insert(0, _LAB_DIR)

import Piriyawatana_Lab1
from Piriyawatana_Lab1 import Courses, Grades, Person, Professors, Student, Students


# ── Helpers ───────────────────────────────────────────────────────────────────

def _rand_str(n=6):
    return "".join(random.choices(string.ascii_lowercase, k=n))


def _rand_mark():
    return round(random.uniform(0, 100), 2)


def _write_student_csv(path, n):
    """Write *n* random student rows directly to a CSV file."""
    g = Grades()
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=Students.HEADERS, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        for i in range(n):
            mark = _rand_mark()
            writer.writerow(
                {
                    "first_name": _rand_str(),
                    "last_name": _rand_str(),
                    "email_address": f"student{i}@test.com",
                    "course_id": f"CS{random.randint(100, 499)}",
                    "grade": g.get_grade_for_mark(mark),
                    "mark": mark,
                }
            )


def _clear_csv(path, headers):
    """Reset a CSV file to just its header row."""
    with open(path, "w", newline="") as f:
        csv.DictWriter(f, fieldnames=headers, quoting=csv.QUOTE_ALL).writeheader()


# ══════════════════════════════════════════════════════════════════════════════
# 1. Student CRUD — addition, deletion, modification
# ══════════════════════════════════════════════════════════════════════════════

class TestStudentAddition(unittest.TestCase):

    def setUp(self):
        _clear_csv(Piriyawatana_Lab1.STUDENTS_FILE, Students.HEADERS)
        self.students = Students()

    # ── single record ──────────────────────────────────────────────────────

    def test_add_one_student(self):
        self.students.add_new_student(
            "Alice", "Smith", "alice@test.com", "CS101", "A", 95
        )
        self.assertEqual(len(self.students._list), 1)
        s = self.students._list[0]
        self.assertEqual(s.first_name, "Alice")
        self.assertEqual(s.email_address, "alice@test.com")
        self.assertEqual(s.mark, 95.0)

    # ── 1 000 records ─────────────────────────────────────────────────────

    def test_add_1000_students(self):
        g = Grades()
        for i in range(1000):
            mark = _rand_mark()
            self.students.add_new_student(
                _rand_str(), _rand_str(),
                f"bulk{i}@test.com", "CS101",
                g.get_grade_for_mark(mark), mark,
            )
        self.assertEqual(len(self.students._list), 1000)

    # ── no duplicate (email, course_id) combo allowed ─────────────────────

    def test_add_duplicate_email_and_course_rejected(self):
        self.students.add_new_student("A", "B", "dup@test.com", "CS101", "B", 80)
        self.students.add_new_student("A", "B", "dup@test.com", "CS101", "B", 80)
        self.assertEqual(len(self.students._list), 1)

    def test_same_email_different_course_allowed(self):
        self.students.add_new_student("A", "B", "multi@test.com", "CS101", "B", 80)
        self.students.add_new_student("A", "B", "multi@test.com", "CS202", "A", 92)
        self.assertEqual(len(self.students._list), 2)

    def test_add_student_empty_email_rejected(self):
        self.students.add_new_student("A", "B", "", "CS101", "B", 80)
        self.assertEqual(len(self.students._list), 0)

    def test_add_student_empty_course_rejected(self):
        self.students.add_new_student("A", "B", "a@test.com", "", "B", 80)
        self.assertEqual(len(self.students._list), 0)


class TestStudentDeletion(unittest.TestCase):

    def setUp(self):
        _clear_csv(Piriyawatana_Lab1.STUDENTS_FILE, Students.HEADERS)
        self.students = Students()
        self.students.add_new_student("Bob", "Jones", "bob@test.com", "CS101", "B", 83)
        self.students.add_new_student("Carol", "White", "carol@test.com", "CS202", "C", 72)

    def test_delete_removes_last_student(self):
        self.students.delete_new_student()
        self.assertEqual(len(self.students._list), 1)
        self.assertEqual(self.students._list[0].email_address, "bob@test.com")

    def test_delete_on_empty_list_no_crash(self):
        self.students.delete_new_student()
        self.students.delete_new_student()
        self.students.delete_new_student()  # list now empty — must not raise
        self.assertEqual(len(self.students._list), 0)


class TestStudentModification(unittest.TestCase):

    def setUp(self):
        _clear_csv(Piriyawatana_Lab1.STUDENTS_FILE, Students.HEADERS)
        self.students = Students()
        self.students.add_new_student(
            "Dave", "Brown", "dave@test.com", "CS101", "D", 62
        )

    def test_update_first_name(self):
        self.students.update_student_record("dave@test.com", first_name="David")
        self.assertEqual(self.students._list[0].first_name, "David")

    def test_update_mark_and_grade(self):
        new_mark = 91
        new_grade = Grades().get_grade_for_mark(new_mark)
        self.students.update_student_record(
            "dave@test.com", mark=new_mark, grade=new_grade
        )
        s = self.students._list[0]
        self.assertEqual(s.mark, 91.0)
        self.assertEqual(s.grade, "A")

    def test_update_course_id(self):
        self.students.update_student_record("dave@test.com", course_id="CS999")
        self.assertEqual(self.students._list[0].course_id, "CS999")

    def test_update_nonexistent_student_no_crash(self):
        self.students.update_student_record("nobody@test.com", first_name="X")


# ══════════════════════════════════════════════════════════════════════════════
# 2. CSV persistence — load previously saved data
# ══════════════════════════════════════════════════════════════════════════════

class TestStudentPersistence(unittest.TestCase):

    def setUp(self):
        _clear_csv(Piriyawatana_Lab1.STUDENTS_FILE, Students.HEADERS)

    def test_persistence_roundtrip(self):
        """Records saved by one Students instance are loaded by a new one."""
        s1 = Students()
        s1.add_new_student("Eve", "Green", "eve@test.com", "CS300", "A", 90)
        s1.add_new_student("Frank", "Black", "frank@test.com", "CS300", "B", 81)

        s2 = Students()
        self.assertEqual(len(s2._list), 2)
        emails = {s.email_address for s in s2._list}
        self.assertIn("eve@test.com", emails)
        self.assertIn("frank@test.com", emails)

    def test_load_1000_records_from_csv(self):
        """Write 1 000 rows directly to CSV; verify they all load correctly."""
        _write_student_csv(Piriyawatana_Lab1.STUDENTS_FILE, 1000)
        loaded = Students()
        self.assertEqual(len(loaded._list), 1000)


# ══════════════════════════════════════════════════════════════════════════════
# 3. Search — with elapsed-time reporting
# ══════════════════════════════════════════════════════════════════════════════

class TestStudentSearch(unittest.TestCase):

    N = 1000  # base dataset size

    def setUp(self):
        # Write N random records, then append one known record for lookup.
        _write_student_csv(Piriyawatana_Lab1.STUDENTS_FILE, self.N)
        with open(Piriyawatana_Lab1.STUDENTS_FILE, "a", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=Students.HEADERS, quoting=csv.QUOTE_ALL
            )
            writer.writerow(
                {
                    "first_name": "Target",
                    "last_name": "User",
                    "email_address": "target@find.com",
                    "course_id": "CS999",
                    "grade": "A",
                    "mark": 95.0,
                }
            )
        self.students = Students()

    def test_dataset_has_at_least_1001_records(self):
        self.assertGreaterEqual(len(self.students._list), self.N + 1)

    def test_search_by_email_found(self):
        t0 = time.perf_counter()
        result = self.students.search_by_email("target@find.com")
        elapsed = time.perf_counter() - t0

        self.assertIsNotNone(result)
        self.assertEqual(result.first_name, "Target")
        print(f"\n    [search_by_email – FOUND   ] {elapsed:.8f} s")

    def test_search_by_email_not_found(self):
        t0 = time.perf_counter()
        result = self.students.search_by_email("nobody@nowhere.com")
        elapsed = time.perf_counter() - t0

        self.assertIsNone(result)
        print(f"\n    [search_by_email – NOT FOUND] {elapsed:.8f} s")

    def test_search_by_name_found(self):
        t0 = time.perf_counter()
        result = self.students.search_by_name("Target", "User")
        elapsed = time.perf_counter() - t0

        self.assertIsNotNone(result)
        self.assertEqual(result.email_address, "target@find.com")
        print(f"\n    [search_by_name  – FOUND   ] {elapsed:.8f} s")

    def test_search_by_name_not_found(self):
        t0 = time.perf_counter()
        result = self.students.search_by_name("Phantom", "Ghost")
        elapsed = time.perf_counter() - t0

        self.assertIsNone(result)
        print(f"\n    [search_by_name  – NOT FOUND] {elapsed:.8f} s")


# ══════════════════════════════════════════════════════════════════════════════
# 4. Sorting — correctness + timing on 1 000 records
# ══════════════════════════════════════════════════════════════════════════════

class TestStudentSort(unittest.TestCase):

    N = 1000

    def setUp(self):
        _write_student_csv(Piriyawatana_Lab1.STUDENTS_FILE, self.N)
        self.students = Students()

    def test_sort_by_name_ascending(self):
        t0 = time.perf_counter()
        self.students.sort_by_name()
        elapsed = time.perf_counter() - t0

        names = [s.full_name().lower() for s in self.students._list]
        self.assertEqual(names, sorted(names))
        print(f"\n    [sort_by_name   ASC ] {self.N} records: {elapsed:.8f} s")

    def test_sort_by_mark_descending(self):
        t0 = time.perf_counter()
        self.students.sort_by_mark_desc()
        elapsed = time.perf_counter() - t0

        marks = [s.mark for s in self.students._list]
        self.assertEqual(marks, sorted(marks, reverse=True))
        print(f"\n    [sort_by_mark   DESC] {self.N} records: {elapsed:.8f} s")

    def test_sort_by_mark_ascending(self):
        t0 = time.perf_counter()
        self.students.sort_by_mark_asc()
        elapsed = time.perf_counter() - t0

        marks = [s.mark for s in self.students._list]
        self.assertEqual(marks, sorted(marks))
        print(f"\n    [sort_by_mark   ASC ] {self.N} records: {elapsed:.8f} s")

    def test_sort_by_email_ascending(self):
        t0 = time.perf_counter()
        self.students.sort_by_email_asc()
        elapsed = time.perf_counter() - t0

        emails = [s.email_address.lower() for s in self.students._list]
        self.assertEqual(emails, sorted(emails))
        print(f"\n    [sort_by_email  ASC ] {self.N} records: {elapsed:.8f} s")

    def test_sort_by_email_descending(self):
        t0 = time.perf_counter()
        self.students.sort_by_email_desc()
        elapsed = time.perf_counter() - t0

        emails = [s.email_address.lower() for s in self.students._list]
        self.assertEqual(emails, sorted(emails, reverse=True))
        print(f"\n    [sort_by_email  DESC] {self.N} records: {elapsed:.8f} s")


# ══════════════════════════════════════════════════════════════════════════════
# 5. Course CRUD
# ══════════════════════════════════════════════════════════════════════════════

class TestCourseCRUD(unittest.TestCase):

    def setUp(self):
        _clear_csv(Piriyawatana_Lab1.COURSES_FILE, Courses.HEADERS)
        self.courses = Courses()

    # ── addition ──────────────────────────────────────────────────────────

    def test_add_single_course(self):
        self.courses.add_new_course("CS101", "3", "Intro to CS")
        self.assertEqual(len(self.courses.courses), 1)
        self.assertEqual(self.courses.courses[0].course_id, "CS101")
        self.assertEqual(self.courses.courses[0].course_name, "Intro to CS")

    def test_add_duplicate_course_rejected(self):
        self.courses.add_new_course("CS101", "3", "Intro to CS")
        self.courses.add_new_course("CS101", "4", "Duplicate")
        self.assertEqual(len(self.courses.courses), 1)

    def test_add_course_empty_id_rejected(self):
        self.courses.add_new_course("", "3", "No ID Course")
        self.assertEqual(len(self.courses.courses), 0)

    def test_add_multiple_courses(self):
        for i in range(5):
            self.courses.add_new_course(f"CS{100 + i}", "3", f"Course {i}")
        self.assertEqual(len(self.courses.courses), 5)

    def test_add_course_persists(self):
        self.courses.add_new_course("CS200", "4", "Data Structures")
        reloaded = Courses()
        self.assertEqual(len(reloaded.courses), 1)
        self.assertEqual(reloaded.courses[0].course_id, "CS200")

    # ── deletion ──────────────────────────────────────────────────────────

    def test_delete_new_course_removes_last(self):
        self.courses.add_new_course("CS101", "3", "First")
        self.courses.add_new_course("CS102", "3", "Second")
        self.courses.delete_new_course()
        self.assertEqual(len(self.courses.courses), 1)
        self.assertEqual(self.courses.courses[0].course_id, "CS101")

    def test_delete_new_course_on_empty_list(self):
        self.courses.delete_new_course()          # must not raise
        self.assertEqual(len(self.courses.courses), 0)

    def test_delete_new_course_hash_table_cleaned(self):
        self.courses.add_new_course("CS300", "3", "Algorithms")
        self.courses.delete_new_course()
        # After deletion the hash table should no longer return the course.
        result = self.courses.get_course("CS300")
        self.assertIsNone(result)

    # ── modification ──────────────────────────────────────────────────────

    def test_modify_course_name(self):
        self.courses.add_new_course("CS101", "3", "Old Name")
        self.courses.modify_course("CS101", course_name="New Name")
        self.assertEqual(self.courses.courses[0].course_name, "New Name")

    def test_modify_course_credits(self):
        self.courses.add_new_course("CS101", "3", "Some Course")
        self.courses.modify_course("CS101", credits="4")
        self.assertEqual(self.courses.courses[0].credits, "4")

    def test_modify_nonexistent_course_no_crash(self):
        self.courses.modify_course("UNKNOWN", course_name="X")

    # ── hash-table lookup ─────────────────────────────────────────────────

    def test_get_course_returns_correct_object(self):
        self.courses.add_new_course("CS404", "3", "Networking")
        result = self.courses.get_course("CS404")
        self.assertIsNotNone(result)
        self.assertEqual(result.course_name, "Networking")

    def test_get_course_not_found_returns_none(self):
        result = self.courses.get_course("CS999")
        self.assertIsNone(result)


# ══════════════════════════════════════════════════════════════════════════════
# 6. Professor CRUD
# ══════════════════════════════════════════════════════════════════════════════

class TestProfessorCRUD(unittest.TestCase):

    def setUp(self):
        _clear_csv(Piriyawatana_Lab1.PROFESSORS_FILE, Professors.HEADERS)
        self.professors = Professors()

    # ── addition ──────────────────────────────────────────────────────────

    def test_add_single_professor(self):
        self.professors.add_new_professor("James", "Smith", "smith@uni.edu", "Associate", "CS101")
        self.assertEqual(len(self.professors.professors), 1)
        self.assertEqual(self.professors.professors[0].full_name(), "James Smith")

    def test_add_multiple_professors(self):
        names = [("Alice", "Park"), ("Brian", "Lee"), ("Clara", "Wu"),
                 ("David", "Kim"), ("Elena", "Cruz")]
        for i, (fn, ln) in enumerate(names):
            self.professors.add_new_professor(fn, ln, f"prof{i}@uni.edu", "Assistant", f"CS10{i}")
        self.assertEqual(len(self.professors.professors), 5)

    def test_add_professor_persists(self):
        self.professors.add_new_professor("Sarah", "Adams", "adams@uni.edu", "Full", "MATH200")
        reloaded = Professors()
        self.assertEqual(len(reloaded.professors), 1)
        self.assertEqual(reloaded.professors[0].full_name(), "Sarah Adams")

    def test_add_duplicate_professor_rejected(self):
        self.professors.add_new_professor("Sarah", "Adams", "adams@uni.edu", "Full", "MATH200")
        self.professors.add_new_professor("Sarah", "Adams", "adams@uni.edu", "Associate", "MATH201")
        self.assertEqual(len(self.professors.professors), 1)

    def test_add_professor_empty_email_rejected(self):
        self.professors.add_new_professor("Tom", "Nguyen", "", "Assistant", "CS999")
        self.assertEqual(len(self.professors.professors), 0)

    # ── deletion ──────────────────────────────────────────────────────────

    def test_delete_professor(self):
        self.professors.add_new_professor("Marcus", "Jones", "jones@uni.edu", "Associate", "BIO101")
        self.professors.delete_professor("Marcus Jones")
        self.assertEqual(len(self.professors.professors), 0)

    def test_delete_professor_not_found_no_crash(self):
        self.professors.delete_professor("Nobody")
        self.assertEqual(len(self.professors.professors), 0)

    def test_delete_correct_professor_when_multiple(self):
        self.professors.add_new_professor("Nina", "Patel", "nina@uni.edu", "Assistant", "PHY100")
        self.professors.add_new_professor("Owen", "Reed", "owen@uni.edu", "Full", "PHY200")
        self.professors.delete_professor("Nina Patel")
        self.assertEqual(len(self.professors.professors), 1)
        self.assertEqual(self.professors.professors[0].full_name(), "Owen Reed")

    # ── modification ──────────────────────────────────────────────────────

    def test_modify_professor_name(self):
        self.professors.add_new_professor("Laura", "Olsen", "old@uni.edu", "Associate", "CS300")
        self.professors.modify_professor_details("Laura Olsen", new_first_name="Laura", new_last_name="Newman")
        self.assertEqual(self.professors.professors[0].full_name(), "Laura Newman")

    def test_modify_professor_email(self):
        self.professors.add_new_professor("Kevin", "Brown", "brown@uni.edu", "Full", "CS400")
        self.professors.modify_professor_details(
            "Kevin Brown", new_email_address="newbrown@uni.edu"
        )
        self.assertEqual(
            self.professors.professors[0].email_address, "newbrown@uni.edu"
        )

    def test_modify_nonexistent_professor_no_crash(self):
        self.professors.modify_professor_details("Ghost", new_first_name="Phantom")


# ══════════════════════════════════════════════════════════════════════════════
# 7. Course sort
# ══════════════════════════════════════════════════════════════════════════════

class TestCourseSort(unittest.TestCase):

    def setUp(self):
        _clear_csv(Piriyawatana_Lab1.COURSES_FILE, Courses.HEADERS)
        self.courses = Courses()
        ids = ["CS301", "CS101", "CS202", "CS450", "CS120"]
        for cid in ids:
            self.courses.add_new_course(cid, "3", f"Course {cid}")

    def test_sort_by_course_id_ascending(self):
        t0 = time.perf_counter()
        self.courses.sort_by_course_id()
        elapsed = time.perf_counter() - t0

        ids = [c.course_id.lower() for c in self.courses.courses]
        self.assertEqual(ids, sorted(ids))
        print(f"\n    [sort_by_course_id  ASC ] {len(ids)} records: {elapsed:.8f} s")


# ══════════════════════════════════════════════════════════════════════════════
# 8. Professor sort
# ══════════════════════════════════════════════════════════════════════════════

class TestProfessorSort(unittest.TestCase):

    def setUp(self):
        _clear_csv(Piriyawatana_Lab1.PROFESSORS_FILE, Professors.HEADERS)
        self.professors = Professors()
        data = [
            ("Zara",  "Hassan",  "zara@uni.edu",    "Full",      "CS400"),
            ("Alice", "Morgan",  "alice@uni.edu",   "Associate", "CS101"),
            ("Mike",  "Torres",  "mike@uni.edu",    "Assistant", "CS202"),
            ("Beth",  "Wallace", "beth@uni.edu",    "Full",      "CS300"),
        ]
        for first_name, last_name, email, rank, cid in data:
            self.professors.add_new_professor(first_name, last_name, email, rank, cid)

    def test_sort_by_email_address_ascending(self):
        t0 = time.perf_counter()
        self.professors.sort_by_email_address()
        elapsed = time.perf_counter() - t0

        emails = [p.email_address.lower() for p in self.professors.professors]
        self.assertEqual(emails, sorted(emails))
        print(f"\n    [sort_by_email_address ASC ] {len(emails)} records: {elapsed:.8f} s")


# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    unittest.main(verbosity=2)
