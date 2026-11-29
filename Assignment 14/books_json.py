"loads books.json, shows the books, then looks up books by title"

import json
import os
import sys

JSONFILE = "books.json"


def load_books(filename):
    "loads the json file into a list of books, each book is a dictionary"
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    try:
        with open(path) as file:
            data = json.load(file)
    except FileNotFoundError:
        print("cant find", filename)
        return []
    except json.JSONDecodeError:
        print(filename, "is not valid json")
        return []

    if type(data)!=dict or type(data.get("books"))!=list:
        print(filename, "doesnt have a books list")
        return []

    books = []
    for book in data["books"]:
        if type(book)==dict and type(book.get("title"))==str and type(book.get("author"))==str and type(book.get("year"))==int:
            books.append(book)
        else:
            print("   skipping a book that is missing something")
    return books


def show_books(books):
    "prints all the books in a table"
    print("Title".ljust(25), "Author".ljust(22), "Year".ljust(6), "Available")
    print("-" * 64)
    for book in books:
        if book.get("available")==True:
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


books = load_books(JSONFILE)
if len(books)==0:
    print("no books to search")
    sys.exit()

print("Books in", JSONFILE)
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
