import sqlite3

# Connect to SQLite (in memory for testing)
conn = sqlite3.connect(':memory:')

# this is important because foreign keys are OFF by default in SQLite
conn.execute("PRAGMA foreign_keys = ON;")

cursor = conn.cursor()

# Helper function to inspect table contents
def print_table(cursor, table_name):
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    print(f"\nTable: {table_name}")
    print(" | ".join(columns))
    print("-" * 30)

    for row in rows:
        print(" | ".join(str(value) for value in row))

# Create tables
cursor.execute("""
    CREATE TABLE student(
               stdID int PRIMARY KEY, 
               stdname text, 
               stdage int
            )
"""
)

cursor.execute("""
    CREATE TABLE registered_courses(
               stdID int, 
               courseID int,
               PRIMARY KEY (stdID, courseID),
               FOREIGN KEY (stdID) REFERENCES student(stdID)
            )
"""
)

cursor.execute("""
    CREATE TABLE grades(
               stdID int, 
               courseID int, 
               grade float,
               PRIMARY KEY (stdID, courseID),
               FOREIGN KEY (stdID, courseID) REFERENCES registered_courses(stdID, courseID)
            )
"""
)

students = [
    (202400001, 'Alice', 20),
    (202400002, 'Bob', 22),
    (202400003, 'Charlie', 21)
]
cursor.executemany("INSERT INTO student VALUES (?, ?, ?)", students)

registered_courses = [
    (202400001, 311),
    (202400001, 350),
    (202400002, 230),
    (202400002, 330),
    (202400003, 201) 
]
cursor.executemany("INSERT INTO registered_courses VALUES (?, ?)", registered_courses)

grades = [
    (202400001, 311, '85.5'),
    (202400001, 350, '83.2'),
    (202400002, 230, '92.4'),
    (202400002, 330, '90.1'),
    (202400003, 201, '87.6')
]
cursor.executemany("INSERT INTO grades VALUES (?, ?, ?)", grades)

conn.commit()

print_table(cursor, "student")
print_table(cursor, "registered_courses")
print_table(cursor, "grades")

# Example SELECT query
cursor.execute("SELECT * FROM student")
print("\nResult of: SELECT * FROM student")
for row in cursor.fetchall():
    print(row)



print("Maximum grade per student:")

cursor.execute("""
    SELECT g.stdID, g.courseID, g.grade AS max_grade
    FROM grades g
    JOIN (
        SELECT stdID, MAX(grade) AS max_grade
        FROM grades
        GROUP BY stdID
    ) max_g ON g.stdID = max_g.stdID AND g.grade = max_g.max_grade
""")
for row in cursor.fetchall():print(row)

print("Average grade per student:")

cursor.execute("""
    SELECT stdID, AVG(grade) AS avg_grade
    FROM grades
    GROUP BY stdID
""")
for row in cursor.fetchall():print(row)

conn.close()