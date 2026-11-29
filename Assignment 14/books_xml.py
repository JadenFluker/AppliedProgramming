"loads books.xml, shows the books, then looks up books by title"

import os
import sys
import xml.etree.ElementTree as ET

XMLFILE = "books.xml"


def load_books(filename):
    "loads the xml file into a list of books, each book is a dictionary"
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    try:
        tree = ET.parse(path)
    except FileNotFoundError:
        print("cant find", filename)
        return []
    except ET.ParseError:
        print(filename, "is not valid xml")
        return []

    root = tree.getroot()
    if root.tag!="library":
        print(filename, "doesnt have a library in it")
        return []

    books = []
    for item in root.findall("book"):
        title = item.findtext("title")
        author = item.findtext("author")
        year = item.findtext("year")
        available = item.findtext("available")
        if title==None or author==None or year==None:
            print("   skipping a book that is missing something")
            continue
        try:
            year = int(year)
        except ValueError:
            print("   skipping a book with a bad year")
            continue
        books.append({"title": title.strip(), "author": author.strip(), "year": year, "available": available!=None and available.strip().lower()=="true"})
    return books


def show_books(books):
    "prints all the books in a table"
    print("Title".ljust(25), "Author".ljust(22), "Year".ljust(6), "Available")
    print("-" * 64)
    for book in books:
        if book["available"]==True:
            available = "yes"
        else:
            available = "no"
        print(book["title"].ljust(25), book["author"].ljust(22), str(book["year"]).ljust(6), available)


def find_book(books, title):
    "looks for a title, upper and lower case dont matter, returns the book or None"
    for book in books:
        if book["title"].lower()==title.lower():
            return book
    return None


def ask_title():
    "asks for a title, a blank answer or the end of the input means quit"
    try:
        return input("Enter a book title (just press Enter to quit): ").strip()
    except EOFError:
        return ""


books = load_books(XMLFILE)
if len(books)==0:
    print("no books to search")
    sys.exit()

print("Books in", XMLFILE)
show_books(books)


print("")
title = ask_title()
while title!="":
    book = find_book(books, title)
    if book==None:
        print("   title:", title)
        print("   title not found")
    else:
        print("   title:", book["title"])
        print("   author:", book["author"])
        print("   year published:", book["year"])
    print("")
    title = ask_title()

print("Done")
