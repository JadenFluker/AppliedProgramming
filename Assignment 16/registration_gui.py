import sys
from tkinter import *
from tkinter import messagebox
from tkinter import ttk

import registration_data
from registration import Student, Instructor, TeachingAssistant, OnlineCourse, InPersonCourse

# course registration app

JSONFILE = "registration.json"

window = Tk()
window.title("Course Registration")

# load json, quit if broken
try:
    data = registration_data.load_data(JSONFILE)
except ValueError as e:
    messagebox.showerror("Error", str(e))
    window.destroy()
    sys.exit()

# object on each listbox line
shown = {}


def person_text(person):
    # one line for the lists
    name = person.get_name()
    if isinstance(person, TeachingAssistant):
        text = name + " - teaching assistant " + person.student_id + " / " + person.employee_id + ", " + str(person.hours_per_week) + " hrs"
    elif isinstance(person, Student):
        text = name + " - student " + person.student_id + " (" + person.major + ")"
    else:
        text = name + " - instructor " + person.employee_id + " (" + person.office + ")"
    return text


def course_text(course):
    text = course.course_id + " - " + course.title + " (" + str(course.credits) + " cr, " + str(course.count_enrolled()) + "/" + str(course.capacity) + ")"
    if course.is_full():
        text += ' FULL'
    return text


def selected_item(listbox):
    # picked object, None if none
    chosen = listbox.curselection()
    if len(chosen)==0:
        return None
    return shown[listbox][chosen[0]]


def fill_list(listbox, items, text_function):
    # fill listbox, keep old pick
    old = selected_item(listbox)
    listbox.delete(0, END)
    for item in items:
        listbox.insert(END, text_function(item))
    shown[listbox] = list(items)
    if old in items:
        listbox.selection_set(items.index(old))


def get_students():
    students = []
    for person in data["people"]:
        if isinstance(person, Student):
            students.append(person)
    return students

def get_instructors():
    instructors = []
    for person in data["people"]:
        if isinstance(person, Instructor):
            instructors.append(person)
    return instructors


def show_course_details():
    # details for picked course
    course = selected_item(course_list)
    if course==None:
        course_info.config(text="pick a course to see the details")
        return
    text = course.get_info() + "\nDepartment: " + course.department.name
    if course.instructor==None:
        text += "\nInstructor: none yet"
    else:
        text += "\nInstructor: " + course.instructor.get_name()
    names = []
    for assistant in course.assistants:
        names.append(assistant.get_name())
    if len(names)==0:
        text = text + "\nAssistants: none"
    else:
        text = text + "\nAssistants: " + ", ".join(names)
    course_info.config(text=text)


def show_schedule():
    student = selected_item(enroll_students)
    schedule_list.delete(0, END)
    if student==None:
        credits_label.config(text="pick a student to see their schedule")
        return
    total = 0
    for course in student.get_schedule():
        schedule_list.insert(END, course.get_info())
        total += course.credits
    credits_label.config(text=student.get_name() + " has " + str(total) + " credits")


def refresh_all():
    fill_list(people_list, data["people"], person_text)
    fill_list(course_list, data["courses"], course_text)
    fill_list(instructor_list, get_instructors(), person_text)
    fill_list(enroll_students, get_students(), person_text)
    fill_list(enroll_courses, data["courses"], course_text)
    show_course_details()
    show_schedule()


def save_and_refresh(message):
    # save, redo lists, show message
    try:
        registration_data.save_data(data, JSONFILE)
    except (OSError, ValueError) as e:
        messagebox.showerror("Error", "couldnt save the file: " + str(e))
        message = message + " (NOT saved)"
    refresh_all()
    status.set(message)


def update_person_fields():
    # turn boxes on and off
    kind = person_type.get()
    if kind=="instructor":
        student_id_box.config(state=DISABLED)
        major_box.config(state=DISABLED)
    else:
        student_id_box.config(state=NORMAL)
        major_box.config(state=NORMAL)
    if kind=="student":
        employee_id_box.config(state=DISABLED)
        office_box.config(state=DISABLED)
    else:
        employee_id_box.config(state=NORMAL)
        office_box.config(state=NORMAL)
    if kind=="ta":
        hours_box.config(state=NORMAL)
    else:
        hours_box.config(state=DISABLED)


def clear_person_form():
    for box in (name_box, email_box, student_id_box, major_box, employee_id_box, office_box, hours_box):
        box.config(state=NORMAL)
        box.delete(0, END)
    update_person_fields()


def add_person_click():
    # add person button
    kind = person_type.get()
    name = name_box.get()
    email = email_box.get()
    try:
        if kind=="student":
            person = Student(name, email, student_id_box.get(), major_box.get())
        elif kind=="instructor":
            person = Instructor(name, email, employee_id_box.get(), office_box.get())
        else:
            try:
                hours = int(hours_box.get())
            except ValueError:
                messagebox.showerror("Error", "Hours per week must be a whole number")
                return
            person = TeachingAssistant(name, email, student_id_box.get(), major_box.get(), employee_id_box.get(), office_box.get(), hours)
        registration_data.add_person(data, person)
    except ValueError as e:
        messagebox.showerror("Error", str(e))
        return
    clear_person_form()
    save_and_refresh("added " + person.get_name())


def update_course_labels():
    # online or in person labels
    if course_type.get()=="online":
        extra1_label.config(text="Platform:")
        extra2_label.config(text="Link:")
    else:
        extra1_label.config(text="Room:")
        extra2_label.config(text="Meeting time:")


def add_course_click():
    # add course button
    try:
        credits = int(credits_box.get())
        capacity = int(capacity_box.get())
    except ValueError:
        messagebox.showerror("Error", "Credits and capacity must be whole numbers")
        return
    try:
        if course_type.get()=="online":
            course = OnlineCourse(course_id_box.get(), title_box.get(), credits, capacity, extra1_box.get(), extra2_box.get())
        else:
            course = InPersonCourse(course_id_box.get(), title_box.get(), credits, capacity, extra1_box.get(), extra2_box.get())
        registration_data.add_course(data, course, department_box.get())
    except ValueError as e:
        messagebox.showerror("Error", str(e))
        return
    for box in (course_id_box, title_box, credits_box, capacity_box, department_box, extra1_box, extra2_box):
        box.delete(0, END)
    save_and_refresh("added " + course.course_id)


def assign_instructor_click():
    # instructor teaches course
    course = selected_item(course_list)
    person = selected_item(instructor_list)
    if course==None or person==None:
        messagebox.showerror("Error", "Pick a course and an instructor first")
        return
    person.assign_course(course)
    save_and_refresh(person.get_name() + " now teaches " + course.course_id)


def add_assistant_click():
    # ta helps with course
    course = selected_item(course_list)
    person = selected_item(instructor_list)
    if course==None or person==None:
        messagebox.showerror("Error", "Pick a course and a teaching assistant first")
        return
    if not isinstance(person, TeachingAssistant):
        messagebox.showerror("Error", person.get_name() + " is not a teaching assistant")
        return
    try:
        person.assist(course)
    except ValueError as e:
        messagebox.showerror("Error", str(e))
        return
    save_and_refresh(person.get_name() + " now assists " + course.course_id)


def register_click():
    # student signs up
    student = selected_item(enroll_students)
    course = selected_item(enroll_courses)
    if student==None or course==None:
        messagebox.showerror("Error", "Pick a student and a course first")
        return
    try:
        student.register(course)
    except ValueError as e:
        messagebox.showerror("Error", str(e))
        return
    save_and_refresh(student.get_name() + " is now in " + course.course_id)

def drop_click():
    student = selected_item(enroll_students)
    course = selected_item(enroll_courses)
    if student==None or course==None:
        messagebox.showerror("Error", "Pick a student and a course first")
        return
    try:
        student.drop(course)
    except ValueError as e:
        messagebox.showerror("Error", str(e))
        return
    save_and_refresh(student.get_name() + " dropped " + course.course_id)


def make_list(parent, width, height):
    # listbox with scrollbar
    frame = Frame(parent)
    listbox = Listbox(frame, width=width, height=height, exportselection=False)
    scroll = Scrollbar(frame, command=listbox.yview)
    listbox.config(yscrollcommand=scroll.set)
    listbox.pack(side=LEFT)
    scroll.pack(side=LEFT, fill=Y)
    return frame, listbox


def add_row(parent, row, text):
    Label(parent, text=text).grid(row=row, column=0, sticky=E, padx=5, pady=2)
    box = Entry(parent, width=26)
    box.grid(row=row, column=1, padx=5, pady=2)
    return box


# tabs and message line
tabs = ttk.Notebook(window)
tabs.grid(row=0, column=0, padx=10, pady=10)
people_tab = Frame(tabs)
course_tab = Frame(tabs)
enroll_tab = Frame(tabs)
tabs.add(people_tab, text="People")
tabs.add(course_tab, text="Courses")
tabs.add(enroll_tab, text="Enroll")

status = StringVar(value='ready')
Label(window, textvariable=status, anchor='w').grid(row=1, column=0, sticky='we', padx=10, pady=(0, 8))


# people tab
Label(people_tab, text="Everyone").grid(row=0, column=0, pady=5)
people_frame, people_list = make_list(people_tab, 62, 17)
people_frame.grid(row=1, column=0, padx=10, pady=5)

person_form = Frame(people_tab)
person_form.grid(row=1, column=1, padx=10, sticky=N)
Label(person_form, text="Add a person", font=('Arial', 11, 'bold')).grid(row=0, column=0, columnspan=2, pady=5)

person_type = StringVar(value="student")
type_row = Frame(person_form)
type_row.grid(row=1, column=0, columnspan=2)
Radiobutton(type_row, text="Student", variable=person_type, value="student", command=update_person_fields).pack(side=LEFT)
Radiobutton(type_row, text="Instructor", variable=person_type, value="instructor", command=update_person_fields).pack(side=LEFT)
Radiobutton(type_row, text="Teaching assistant", variable=person_type, value="ta", command=update_person_fields).pack(side=LEFT)

name_box = add_row(person_form, 2, "Name:")
email_box = add_row(person_form, 3, "Email:")
student_id_box = add_row(person_form, 4, "Student ID:")
major_box = add_row(person_form, 5, "Major:")
employee_id_box = add_row(person_form, 6, "Employee ID:")
office_box = add_row(person_form, 7, "Office:")
hours_box = add_row(person_form, 8, "Hours per week:")
update_person_fields()
Button(person_form, text="Add person", width=12, command=add_person_click).grid(row=9, column=0, columnspan=2, pady=10)


# courses tab
Label(course_tab, text="Courses").grid(row=0, column=0, pady=5)
course_frame, course_list = make_list(course_tab, 62, 8)
course_frame.grid(row=1, column=0, padx=10, pady=5)
course_list.bind('<<ListboxSelect>>', lambda event: show_course_details())
course_info = Label(course_tab, text="", justify=LEFT, anchor="w", width=60, height=6, wraplength=410)
course_info.grid(row=2, column=0, padx=10)

Label(course_tab, text="Instructors and teaching assistants").grid(row=3, column=0, pady=5)
instructor_frame, instructor_list = make_list(course_tab, 62, 4)
instructor_frame.grid(row=4, column=0, padx=10)
instructor_buttons = Frame(course_tab)
instructor_buttons.grid(row=5, column=0, pady=8)
Button(instructor_buttons, text="Assign instructor", command=assign_instructor_click).pack(side=LEFT, padx=5)
Button(instructor_buttons, text="Add assistant", command=add_assistant_click).pack(side=LEFT, padx=5)

course_form = Frame(course_tab)
course_form.grid(row=0, column=1, rowspan=6, padx=10, sticky=N)
Label(course_form, text="Add a course", font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=2, pady=5)
course_id_box = add_row(course_form, 1, "Course ID:")
title_box = add_row(course_form, 2, "Title:")
credits_box = add_row(course_form, 3, "Credits (1-6):")
capacity_box = add_row(course_form, 4, "Capacity:")
department_box = add_row(course_form, 5, "Department:")

course_type = StringVar(value="online")
course_type_row = Frame(course_form)
course_type_row.grid(row=6, column=0, columnspan=2)
Radiobutton(course_type_row, text="Online", variable=course_type, value="online", command=update_course_labels).pack(side=LEFT)
Radiobutton(course_type_row, text="In person", variable=course_type, value="inperson", command=update_course_labels).pack(side=LEFT)

extra1_label = Label(course_form, text="Platform:")
extra1_label.grid(row=7, column=0, sticky=E, padx=5, pady=2)
extra1_box = Entry(course_form, width=26)
extra1_box.grid(row=7, column=1, padx=5, pady=2)
extra2_label = Label(course_form, text="Link:")
extra2_label.grid(row=8, column=0, sticky=E, padx=5, pady=2)
extra2_box = Entry(course_form, width=26)
extra2_box.grid(row=8, column=1, padx=5, pady=2)
Button(course_form, text="Add course", width=12, command=add_course_click).grid(row=9, column=0, columnspan=2, pady=10)


# enroll tab
Label(enroll_tab, text="Students").grid(row=0, column=0, pady=5)
Label(enroll_tab, text="Courses").grid(row=0, column=1, pady=5)
students_frame, enroll_students = make_list(enroll_tab, 50, 10)
students_frame.grid(row=1, column=0, padx=10)
courses_frame, enroll_courses = make_list(enroll_tab, 50, 10)
courses_frame.grid(row=1, column=1, padx=10)
enroll_students.bind("<<ListboxSelect>>", lambda event: show_schedule())

enroll_buttons = Frame(enroll_tab)
enroll_buttons.grid(row=2, column=0, columnspan=2, pady=8)
Button(enroll_buttons, text="Register", width=12, command=register_click).pack(side=LEFT, padx=5)
Button(enroll_buttons, text="Drop", width=12, command=drop_click).pack(side=LEFT, padx=5)

credits_label = Label(enroll_tab, text="", font=("Arial", 11, "bold"))
credits_label.grid(row=3, column=0, columnspan=2)
schedule_frame, schedule_list = make_list(enroll_tab, 105, 5)
schedule_frame.grid(row=4, column=0, columnspan=2, padx=10, pady=(0, 10))


refresh_all()

# keep window open
window.mainloop()
