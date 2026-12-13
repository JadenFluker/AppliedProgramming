import json
import os

from registration import check_text
from registration import Student, Instructor, TeachingAssistant
from registration import OnlineCourse, InPersonCourse, Department, Enrollment


def make_path(filename):
    "the file is looked for in the same folder as this program"
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)


def new_data():
    "an empty set of lists, this is what the whole program keeps its objects in"
    return {"departments": [], "courses": [], "people": []}


def find_student(data, student_id):
    "finds a student by id, tas count too. None if not found"
    for person in data["people"]:
        if isinstance(person, Student) and person.student_id==student_id:
            return person
    return None


def find_instructor(data, employee_id):
    "finds an instructor by employee id, tas count too. None if not found"
    for person in data["people"]:
        if isinstance(person, Instructor) and person.employee_id==employee_id:
            return person
    return None


def find_course(data, course_id):
    "finds a course by id. None if there isnt one"
    for course in data["courses"]:
        if course.course_id==course_id:
            return course
    return None


def find_department(data, name):
    "finds a department by name, any case. None if not found"
    for department in data["departments"]:
        if department.name.lower()==name.strip().lower():
            return department
    return None


def get_department(data, name):
    "finds a department by name, makes it if it isnt there yet"
    name = check_text(name, "department")
    department = find_department(data, name)
    if department==None:
        department = Department(name)
        data["departments"].append(department)
    return department


def add_person(data, person):
    "adds a person, refuses a student id or employee id that is already used"
    if isinstance(person, Student) and find_student(data, person.student_id)!=None:
        raise ValueError("student id " + person.student_id + " is already used")
    if isinstance(person, Instructor) and find_instructor(data, person.employee_id)!=None:
        raise ValueError("employee id " + person.employee_id + " is already used")
    data["people"].append(person)


def add_course(data, course, department_name):
    "adds a course to a department, refuses a course id that is already used"
    if find_course(data, course.course_id)!=None:
        raise ValueError("course id " + course.course_id + " is already used")
    department = get_department(data, department_name)
    department.add_course(course)
    data["courses"].append(course)


def build_person(item):
    "makes a person from one dictionary in the file"
    kind = item["kind"]
    if kind=="student":
        return Student(item["name"], item["email"], item["student_id"], item["major"])
    if kind=="instructor":
        return Instructor(item["name"], item["email"], item["employee_id"], item["office"])
    if kind=="ta":
        return TeachingAssistant(item["name"], item["email"], item["student_id"], item["major"], item["employee_id"], item["office"], item["hours_per_week"])
    raise ValueError("unknown kind of person: " + str(kind))


def build_course(data, item):
    "makes a course from one dictionary in the file"
    kind = item["kind"]
    if kind=="online":
        course = OnlineCourse(item["course_id"], item["title"], item["credits"], item["capacity"], item["platform"], item["link"])
    elif kind=="inperson":
        course = InPersonCourse(item["course_id"], item["title"], item["credits"], item["capacity"], item["room"], item["meeting_time"])
    else:
        raise ValueError("unknown kind of course: " + str(kind))
    add_course(data, course, item["department"])

    if item.get("instructor")!=None:
        instructor = find_instructor(data, item["instructor"])
        if instructor==None:
            raise ValueError("no instructor with employee id " + str(item["instructor"]))
        instructor.assign_course(course)

    for employee_id in item.get("assistants", []):
        assistant = find_instructor(data, employee_id)
        if not isinstance(assistant, TeachingAssistant):
            raise ValueError("employee id " + str(employee_id) + " is not a teaching assistant")
        assistant.assist(course)


def build_data(raw):
    "makes all the objects from what json.load gave back"
    if type(raw)!=dict:
        raise ValueError("the file should start with a { }")
    data = new_data()
    for name in raw.get("departments", []):
        get_department(data, name)
    for item in raw.get("people", []):
        add_person(data, build_person(item))
    for item in raw.get("courses", []):
        build_course(data, item)
    for item in raw.get("enrollments", []):
        student = find_student(data, item["student_id"])
        course = find_course(data, item["course_id"])
        if student==None or course==None:
            raise ValueError("an enrollment has a student id or course id that doesnt exist")
        Enrollment(student, course, item["date"], item["status"])
    return data


def load_data(filename):
    "loads the json file. no file is empty data, broken file is a ValueError"
    path = make_path(filename)
    if not os.path.exists(path):
        return new_data()
    try:
        with open(path, encoding="utf-8") as file:
            raw = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError(filename + " is not valid json")
    except OSError as e:
        raise ValueError("cant read " + filename + ": " + str(e))
    try:
        return build_data(raw)
    except (KeyError, TypeError, AttributeError) as e:
        raise ValueError(filename + " is missing something or has the wrong kind of value in it (" + repr(e) + ")")
    except ValueError as e:
        raise ValueError(filename + ": " + str(e))


def save_data(data, filename):
    "turns the objects back into dictionaries and writes the json file"
    raw = {"departments": [], "courses": [], "people": [], "enrollments": []}

    for department in data["departments"]:
        raw["departments"].append(department.name)

    for person in data["people"]:
        if isinstance(person, TeachingAssistant):
            item = {"kind": "ta", "name": person.get_name(), "email": person.get_email(), "student_id": person.student_id, "major": person.major, "employee_id": person.employee_id, "office": person.office, "hours_per_week": person.hours_per_week}
        elif isinstance(person, Student):
            item = {"kind": "student", "name": person.get_name(), "email": person.get_email(), "student_id": person.student_id, "major": person.major}
        else:
            item = {"kind": "instructor", "name": person.get_name(), "email": person.get_email(), "employee_id": person.employee_id, "office": person.office}
        raw["people"].append(item)

    for course in data["courses"]:
        if isinstance(course, OnlineCourse):
            item = {"kind": "online", "course_id": course.course_id, "title": course.title, "credits": course.credits, "capacity": course.capacity, "department": course.department.name, "platform": course.platform, "link": course.link}
        elif isinstance(course, InPersonCourse):
            item = {"kind": "inperson", "course_id": course.course_id, "title": course.title, "credits": course.credits, "capacity": course.capacity, "department": course.department.name, "room": course.room, "meeting_time": course.meeting_time}
        else:
            raise ValueError("cant save " + course.course_id + ", it has to be an online or in person course")
        if course.instructor==None:
            item["instructor"] = None
        else:
            item["instructor"] = course.instructor.employee_id
        item["assistants"] = []
        for assistant in course.assistants:
            item["assistants"].append(assistant.employee_id)
        raw["courses"].append(item)

    for person in data["people"]:
        if isinstance(person, Student):
            for enrollment in person.enrollments:
                raw["enrollments"].append({"student_id": person.student_id, "course_id": enrollment.course.course_id, "date": enrollment.date, "status": enrollment.status})

    with open(make_path(filename), "w", encoding="utf-8") as file:
        json.dump(raw, file, indent=1, ensure_ascii=False)
        file.write("\n")
