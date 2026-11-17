import os
import sqlite3
from werkzeug.security import generate_password_hash


def get_dbconnection():
    backend_folder = os.path.dirname(os.path.abspath(__file__))
    database_path = os.path.join(backend_folder, "Examportal_database.db")

    conn = sqlite3.connect(database_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn



def exam_database():
    """CREATE the Examination database with the users Table."""
    conn = get_dbconnection()
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(examination_slots)")
    # Check examination_slots columns
    columns = [
        column[1]
        for column in cursor.execute(
            "PRAGMA table_info(examination_slots)"
        ).fetchall()
    ]

    # Add seats_left
    if "seats_left" not in columns:
        cursor.execute("""
            ALTER TABLE examination_slots
            ADD COLUMN seats_left INTEGER NOT NULL DEFAULT 0
        """)
        conn.commit()
        print("seats_left column added successfully")
    else:
        print("seats_left column already exists")

    # Check examination_slots columns again
    columns = [
        column[1]
        for column in cursor.execute(
            "PRAGMA table_info(examination_slots)"
        ).fetchall()
    ]

    # Add created_by
    if "created_by" not in columns:
        cursor.execute("""
            ALTER TABLE examination_slots
            ADD COLUMN created_by INTEGER
            REFERENCES all_users(id)
        """)
        conn.commit()
        print("created_by column added successfully")
    else:
        print("created_by column already exists")

    cursor.execute("""CREATE TABLE IF NOT EXISTS all_users(
                id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                   
                role TEXT NOT NULL
                    CHECK (role IN ('admin','student','examiner')),
                   
                is_active INTEGER NOT NULL DEFAULT 1,
                    CHECK (is_active in (0,1))
                )""")
    #creating admin as it is presuser
    existing_admin = cursor.execute(
    "SELECT 1 FROM all_users WHERE email=?",
    ("examadmin@gmail.com",)
    ).fetchone()

    if existing_admin is None:
        admin_password = generate_password_hash('admin123')

        conn.execute("""
            INSERT INTO all_users(full_name,email,password_hash,role)
            VALUES(?,?,?,?)
        """, (
            "Portal admin",
            "examadmin@gmail.com",
            admin_password,
            "admin"
        ))

    cursor.execute("""CREATE TABLE IF NOT EXISTS courses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                code TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Active',
                    CHECK (status IN ('Active','Inactive','Archived'))
                )
                """)
    
    cursor.execute("""CREATE TABLE IF NOT EXISTS examination(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                exam_type TEXT NOT NULL DEFAULT 'Viva'
                    CHECK (exam_type IN ('Viva','Practical','Project Demo','Assesment')),
                duration_min INTEGER NOT NULL
                   CHECK (duration_min > 0),
                Max_marks REAL NOT NULL
                   CHECK (Max_marks > 0),
                slot_creation_start DATETIME,
                slot_creation_end DATETIME,
                slot_booking_start DATETIME,
                slot_booking_end DATETIME,
                instruction TEXT,
                status TEXT NOT NULL DEFAULT 'Draft'
                    CHECK (status IN('Draft','Slot Creation','Booking Open','Closed','Completed')),
                created_by INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_by DATETIME,
                   
                FOREIGN KEY (course_id) REFERENCES courses(id),
                FOREIGN KEY (created_by) REFERENCES all_users(id)
                )
                """)
    cursor.execute("""CREATE TABLE IF NOT EXISTS examination_rubirc(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   examination_id INTEGER NOT NULL,
                   criterion_name TEXT NOT NULL,
                   max_marks INTEGER NOT NULL,
                   weightage INTEGER NOT NULL,
                   description TEXT,

                   FOREIGN KEY (examination_id) REFERENCES examination(id)

                   CHECK (max_marks > 0)
                   )
                   """)
    cursor.execute("""CREATE TABLE IF NOT EXISTS examination_slots(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   examination_id INTEGER NOT NULL,
                   examiner_id INTEGER NOT NULL,
                   slot_date DATE NOT NULL,
                   Start_time TEXT NOT NULL,
                   end_time TEXT NOT NULL,
                   max_capacity INTEGER NOT NULL,
                   
                   status TEXT NOT NULL DEFAULT 'Available'
                        CHECK (status IN ('Available','Full','Completed','Cancelled')),
                   created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                   updated_at DATETIME,

                   FOREIGN KEY (examination_id) REFERENCES examination(id),
                   FOREIGN KEY (examiner_id) REFERENCES all_users(id),

                   CHECK (max_capacity > 0), 
                   CHECK (start_time < end_time)
                   )
                   """)
    cursor.execute("""CREATE TABLE IF NOT EXISTS booking_slots(
                   booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                   student_id INTEGER NOT NULL,
                   slot_id INTEGER NOT NULL,
                   bookin_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                   status TEXT NOT NULL DEFAULT 'Booked'
                        CHECK (status IN ('Booked','Completed','Cancelled')),
                   cancelled_at TIMESTAMP,

                   FOREIGN KEY (student_id) REFERENCES all_users(id)
                   FOREIGN KEY (slot_id) REFERENCES examination_slots(id)
                   )
                   """)
    cursor.execute("DROP TABLE IF EXISTS evaluation_details")
    cursor.execute("DROP TABLE IF EXISTS evaluation")
    cursor.execute("""CREATE TABLE evaluation (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER NOT NULL,
        student_id INTEGER NOT NULL,
        examiner_id INTEGER NOT NULL,
        total_marks INTEGER NOT NULL,
        remarks TEXT NOT NULL,
        evaluation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status TEXT NOT NULL DEFAULT 'Passed'
            CHECK (status IN ('Passed', 'Failed')),

        FOREIGN KEY (student_id) REFERENCES all_users(id),
        FOREIGN KEY (booking_id) REFERENCES booking_slots(booking_id),
        FOREIGN KEY (examiner_id) REFERENCES all_users(id)
    )
""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS examiner_profile(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   contact_details TEXT NOT NULL,
                   department TEXT NOT NULL,
                   status TEXT NOT NULL DEFAULT 'Updated'
                        CHECK (status IN ('UPDATED','PEDNING'))
                   )
                   """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS examination_examiner_assignments (
            assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            examination_id INTEGER NOT NULL,
            examiner_id INTEGER NOT NULL,
            assigned_at TEXT DEFAULT CURRENT_TIMESTAMP,
            status TEXT NOT NULL DEFAULT 'Assigned'
                CHECK (status IN ('Assigned', 'Inactive')),

            FOREIGN KEY (examination_id)
                REFERENCES examination(id),

            FOREIGN KEY (examiner_id)
                REFERENCES all_users(id),

            UNIQUE (examination_id, examiner_id)
        )
    """)
    cursor.execute("""
    CREATE TABLE evaluation_details (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        evaluation_id INTEGER NOT NULL,
        rubric_id INTEGER NOT NULL,
        marks_obtained REAL NOT NULL,

        FOREIGN KEY (evaluation_id) REFERENCES evaluation(id),
        FOREIGN KEY (rubric_id) REFERENCES examination_rubirc(id),

        UNIQUE (evaluation_id, rubric_id)
    )
""")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            examiner_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER NOT NULL DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (examiner_id) REFERENCES all_users(id));
        """)
    notification_columns = conn.execute(
    "PRAGMA table_info(notifications)"
).fetchall()

    existing_columns = [column["name"] for column in notification_columns]

    if "student_id" not in existing_columns:
        conn.execute("""
        ALTER TABLE notifications
        ADD COLUMN student_id INTEGER
        REFERENCES all_users(id)
    """)
        conn.commit()
        print("student_id column added to notifications")
    else:
        print("student_id column already exists")

    conn.commit()

    # Verify assignment table
    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name = 'examination_examiner_assignments'
    """)

    result = cursor.fetchone()

    print("Assignment table:", result)

    conn.close()


if __name__ == "__main__":
    exam_database()
    print("DATABASE ALL TABLES CREATED")