"""Feature modules, in the order in which they were delivered.

Every user story is a vertical slice: one Python module that registers its
routes and one browser module that renders its screen.  A new story is added by
creating the two files and appending the module name below -- exactly what the
``feature/us0x-...`` branches do in the Git history.
"""

MODULES: list[str] = [
    "overview",       # dashboard indicators and health check
    "us01_students",  # US01 -- register a student
    "us05_courses",   # US05 -- manage courses
    "us03_grades",    # US03 -- add grades
    "us04_transcripts",  # US04 -- view grades
    "us02_edit_student",  # US02 -- modify a student
]
