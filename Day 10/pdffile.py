import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

# Folder to store the 5 PDFs
OUTPUT_DIR = "college_notes_pdfs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 5 Separate College Notes Documents
notes_data = [
    {
        "filename": "Unit1_Python_Basics.pdf",
        "subject_code": "GE3151",
        "subject_name": "Problem Solving and Python Programming",
        "unit": "Unit 1: Python Basics and Algorithmic Problem Solving",
        "content": (
            "1. Introduction to Algorithms and Flowcharts:\n"
            "An algorithm is a step-by-step procedure to solve a computational problem. "
            "Flowcharts use standard graphical symbols to represent control flow.\n\n"
            "2. Variables, Data Types, and Operators:\n"
            "Python uses dynamic typing. Core data types include int, float, str, bool, and NoneType. "
            "Operators include arithmetic (+, -, *, /, //, %, **), relational (==, !=, <, >), "
            "and logical (and, or, not) operators with strict precedence rules."
        ),
    },
    {
        "filename": "Unit2_Control_Flow.pdf",
        "subject_code": "GE3151",
        "subject_name": "Problem Solving and Python Programming",
        "unit": "Unit 2: Control Flow and Iteration",
        "content": (
            "1. Conditional Branching:\n"
            "Decision-making in Python relies on if, elif, and else blocks controlled by indentation.\n\n"
            "2. Iterative Loops:\n"
            "The for loop iterates over sequences using range() or iterables. "
            "The while loop executes repeatedly as long as a boolean condition remains True.\n\n"
            "3. Loop Control Statements:\n"
            "break exits the loop immediately, continue skips the current iteration, "
            "and pass acts as a null placeholder statement."
        ),
    },
    {
        "filename": "Unit3_Python_Functions.pdf",
        "subject_code": "GE3151",
        "subject_name": "Problem Solving and Python Programming",
        "unit": "Unit 3: Modular Programming and Python Functions",
        "content": (
            "1. Defining Python Functions:\n"
            "Python functions are reusable blocks of organized code defined using the def keyword. "
            "Functions promote modularity, code reuse, and easier debugging.\n\n"
            "2. Function Arguments and Return Values:\n"
            "Python functions support positional arguments, keyword arguments, default parameters, "
            "and arbitrary argument lists (*args and **kwargs). The return statement sends output "
            "back to the caller, defaulting to None if omitted."
        ),
    },
    {
        "filename": "Unit4_Scope_Lambda_Recursion.pdf",
        "subject_code": "GE3151",
        "subject_name": "Problem Solving and Python Programming",
        "unit": "Unit 4: Variable Scope, Anonymous Expressions, and Recursion",
        "content": (
            "1. Variable Scope and Lifetime (LEGB Rule):\n"
            "Name resolution follows Local, Enclosing, Global, and Built-in scopes. "
            "The global and nonlocal keywords allow modifying outer variables inside nested blocks.\n\n"
            "2. Anonymous Lambda Expressions:\n"
            "Single-expression subroutines can be created inline using the lambda keyword, "
            "commonly paired with map(), filter(), and sorted().\n\n"
            "3. Recursive Subroutines:\n"
            "Recursion occurs when a subroutine invokes itself with a smaller subproblem until "
            "reaching a base termination condition on the call stack."
        ),
    },
    {
        "filename": "Unit5_Data_Structures.pdf",
        "subject_code": "GE3151",
        "subject_name": "Problem Solving and Python Programming",
        "unit": "Unit 5: Core Python Data Structures",
        "content": (
            "1. Lists and Tuples:\n"
            "Lists are mutable, ordered sequences supporting indexing, slicing, and list comprehensions. "
            "Tuples are immutable sequences used for fixed collections and tuple unpacking.\n\n"
            "2. Sets and Dictionaries:\n"
            "Sets store unique unordered elements and support union, intersection, and difference. "
            "Dictionaries store key-value pairs backed by hash tables for O(1) average-case lookup."
        ),
    },
]

def create_pdf(note: dict):
    filepath = os.path.join(OUTPUT_DIR, note["filename"])
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter

    # Header
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, height - 50, f"Subject Code: {note['subject_code']} | {note['subject_name']}")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, height - 75, note["unit"])
    c.line(50, height - 85, width - 50, height - 85)

    # Body text with automatic line wrapping
    c.setFont("Helvetica", 11)
    y_position = height - 115
    for paragraph in note["content"].split("\n"):
        if paragraph.strip() == "":
            y_position -= 12
            continue
        wrapped_lines = simpleSplit(paragraph, "Helvetica", 11, width - 100)
        for line in wrapped_lines:
            c.drawString(50, y_position, line)
            y_position -= 16

    c.save()
    print(f"Created: {filepath}")

if __name__ == "__main__":
    for note in notes_data:
        create_pdf(note)
    print("\nAll 5 PDF files generated successfully!")