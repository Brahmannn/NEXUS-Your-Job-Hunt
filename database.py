import sqlite3

# DATABASE CONNECTION
conn = sqlite3.connect(
    "jobportal.db",
    check_same_thread=False
)

cursor = conn.cursor()


# =========================
# USERS TABLE
# =========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    password TEXT
)
""")


# =========================
# JOBS TABLE
# =========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS jobs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    company TEXT,
    location TEXT,
    salary TEXT,
    description TEXT
)
""")


# =========================
# APPLICATIONS TABLE
# =========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS applications(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    applicant_name TEXT,
    applicant_email TEXT,
    job_id INTEGER,
    job_title TEXT
)
""")


# SAVE CHANGES
conn.commit()