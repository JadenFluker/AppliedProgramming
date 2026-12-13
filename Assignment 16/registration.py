import datetime


def check_text(value, label):
    "makes sure the value is text that isnt empty, trims the spaces"
    if type(value)!=str or value.strip()=="":
        raise ValueError(label + " cant be empty")
    return value.strip()


def check_number(value, label, smallest, largest):
    "makes sure the value is a whole number between smallest and largest"
    if type(value)!=int or value<smallest or value>largest:
        raise ValueError(label + " must be a whole number from " + str(smallest) + " to " + str(largest))
    return value


class Person:
    "a person with a name and an email"

    def __init__(self, name, email):
        "the name cant be empty and the email needs an @"
        self.__name = check_text(name, "name")
        self.__email = check_text(email, "email")
        if "@" not in self.__email:
            raise ValueError("email needs an @")

    def get_name(self):
        return self.__name

    def get_email(self):
        return self.__email


class Student(Person):
    "a student, can register for courses"

    def __init__(self, name, email, student_id, major):
        "a person plus a student id and a major"
        Person.__init__(self, name, email)
        self.student_id = check_text(student_id, "student id")
        self.major = check_text(major, "major")
        self.enrollments = []

    def register(self, course):
        "signs up for a course, refuses if already in it or if it is full"
        for enrollment in self.enrollments:
            if enrollment.course is course and enrollment.status=="enrolled":
                raise ValueError(self.get_name() + " is already in " + course.course_id)
        if course.is_full():
            raise ValueError(course.course_id + " is full")
        return Enrollment(self, course)

    def drop(self, course):
        "cancels the enrollment for a course"
        for enrollment in self.enrollments:
            if enrollment.course is course and enrollment.status=="enrolled":
                enrollment.cancel()
                return
        raise ValueError(self.get_name() + " is not in " + course.course_id)

    def get_schedule(self):
        "returns the courses the student is in right now"
        courses = []
        for enrollment in self.enrollments:
            if enrollment.status=="enrolled":
                courses.append(enrollment.course)
        return courses


class Instructor(Person):
    "an instructor, teaches courses"

    def __init__(self, name, email, employee_id, office):
        "a person plus an employee id and an office"
        Person.__init__(self, name, email)
        self.employee_id = check_text(employee_id, "employee id")
        self.office = check_text(office, "office")
        self.courses = []

    def assign_course(self, course):
        "makes this instructor teach the course, the old instructor loses it"
        if not isinstance(course, Course):
            raise ValueError("that is not a course")
        if course.instructor!=None:
            course.instructor.courses.remove(course)
        course.instructor = self
        self.courses.append(course)

    def get_courses(self):
        return list(self.courses)


class TeachingAssistant(Student, Instructor):
    "a student that also helps teach, so it is both a Student and an Instructor"

    def __init__(self, name, email, student_id, major, employee_id, office, hours_per_week):
        "student and instructor stuff plus hours per week"
        Student.__init__(self, name, email, student_id, major)
        Instructor.__init__(self, name, email, employee_id, office)
        self.hours_per_week = check_number(hours_per_week, "hours per week", 1, 40)
        self.assisting = []

    def assist(self, course):
        "helps with a course, refuses if already helping with it"
        if not isinstance(course, Course):
            raise ValueError("that is not a course")
        if course in self.assisting:
            raise ValueError(self.get_name() + " already assists " + course.course_id)
        self.assisting.append(course)
        course.assistants.append(self)


class Course:
    "a course, students can sign up until it is full"

    def __init__(self, course_id, title, credits, capacity):
        "id and title are text, credits is 1 to 6 and capacity is 1 to 500"
        self.course_id = check_text(course_id, "course id")
        self.title = check_text(title, "title")
        self.credits = check_number(credits, "credits", 1, 6)
        self.capacity = check_number(capacity, "capacity", 1, 500)
        self.enrollments = []
        self.instructor = None
        self.assistants = []
        self.department = None

    def count_enrolled(self):
        "how many students are in the course right now"
        count = 0
        for enrollment in self.enrollments:
            if enrollment.status=="enrolled":
                count = count + 1
        return count

    def is_full(self):
        "true when every seat is taken"
        return self.count_enrolled()>=self.capacity

    def get_info(self):
        "one line about the course"
        return self.course_id + " - " + self.title + ", " + str(self.credits) + " credits, " + str(self.count_enrolled()) + "/" + str(self.capacity) + " seats taken"


class OnlineCourse(Course):
    "a course that is online"

    def __init__(self, course_id, title, credits, capacity, platform, link):
        "a course plus the platform and a link"
        Course.__init__(self, course_id, title, credits, capacity)
        self.platform = check_text(platform, "platform")
        self.link = check_text(link, "link")

    def get_info(self):
        "overrides Course, adds the platform and link"
        return Course.get_info(self) + ", online on " + self.platform + " (" + self.link + ")"


class InPersonCourse(Course):
    "a course that meets in a room"

    def __init__(self, course_id, title, credits, capacity, room, meeting_time):
        "a course plus the room and the meeting time"
        Course.__init__(self, course_id, title, credits, capacity)
        self.room = check_text(room, "room")
        self.meeting_time = check_text(meeting_time, "meeting time")

    def get_info(self):
        "overrides Course, adds the room and meeting time"
        return Course.get_info(self) + ", in " + self.room + ", " + self.meeting_time


class Department:
    "a department that offers courses"

    def __init__(self, name):
        "the name cant be empty"
        self.name = check_text(name, "department name")
        self.courses = []

    def add_course(self, course):
        "the department offers the course, the old department loses it"
        if not isinstance(course, Course):
            raise ValueError("that is not a course")
        if course.department!=None:
            course.department.courses.remove(course)
        course.department = self
        self.courses.append(course)

    def list_courses(self):
        "returns the courses the department offers"
        return list(self.courses)


class Enrollment:
    "connects one student to one course"

    def __init__(self, student, course, date=None, status="enrolled"):
        "date is like 2026-12-09, today if left out. adds itself to both lists"
        if not isinstance(student, Student) or not isinstance(course, Course):
            raise ValueError("an enrollment needs a student and a course")
        if date==None:
            date = str(datetime.date.today())
        try:
            datetime.date.fromisoformat(date)
        except (TypeError, ValueError):
            raise ValueError("date has to look like 2026-12-09")
        if status!="enrolled" and status!="cancelled":
            raise ValueError("status has to be enrolled or cancelled")
        self.student = student
        self.course = course
        self.date = date
        self.status = status
        student.enrollments.append(self)
        course.enrollments.append(self)

    def cancel(self):
        "cancels the enrollment, the seat opens back up"
        if self.status=="cancelled":
            raise ValueError("that enrollment is already cancelled")
        self.status = "cancelled"
