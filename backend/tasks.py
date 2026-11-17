
import html
from celery_config import celery
from database import get_dbconnection
from email_service import send_email
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import csv
import os
import uuid


@celery.task
def test_task(a, b):
    return a + b


@celery.task
def send_daily_exam_reminders():

    print("Daily examination reminder task started")

    conn = None
    sent_count = 0
    failed_count = 0

    try:
        conn = get_dbconnection()

        # Get tomorrow's date in Indian Standard Time
        tomorrow = (
            datetime.now(ZoneInfo("Asia/Kolkata")) + timedelta(days=1)
        ).date().isoformat()

        # Fetch tomorrow's booked examinations
        reminders = conn.execute("""
            SELECT
                b.booking_id,
                student.full_name AS student_name,
                student.email AS student_email,
                e.name AS examination_name,
                e.exam_type,
                e.instruction,
                s.slot_date,
                s.Start_time,
                s.end_time,
                examiner.full_name AS examiner_name

            FROM booking_slots b

            JOIN all_users student
                ON b.student_id = student.id

            JOIN examination_slots s
                ON b.slot_id = s.id

            JOIN examination e
                ON s.examination_id = e.id

            JOIN all_users examiner
                ON s.examiner_id = examiner.id

            WHERE b.status = 'Booked'
              AND s.status != 'Cancelled'
              AND s.slot_date = ?
              AND student.role = 'student'
              AND student.is_active = 1
              AND examiner.role = 'examiner'
              AND examiner.is_active = 1

        """, (tomorrow,)).fetchall()

        print(f"Found {len(reminders)} examination bookings for {tomorrow}")

        for reminder in reminders:

            if not reminder["student_email"]:
                print(
                    f"Email missing for student: "
                    f"{reminder['student_name']}"
                )
                failed_count += 1
                continue

            instruction = (
                reminder["instruction"]
                if reminder["instruction"]
                else "Please follow the examination instruction provided by your course instructor."
            )

            subject = (
                f"ExamPortal - Reminder: "
                f"{reminder['examination_name']}"
            )

            body = f"""
Hello {reminder['student_name']},

This is a reminder about your upcoming examination.

Examination Name: {reminder['examination_name']}
Examination Type: {reminder['exam_type']}
Date: {reminder['slot_date']}
Start Time: {reminder['Start_time']}
End Time: {reminder['end_time']}
Assigned Examiner: {reminder['examiner_name']}

Examination Instruction:
{instruction}

Please be prepared and attend your examination on time.

Regards,
ExamPortal Team
"""

            try:
                send_email(
                    to_email=reminder["student_email"],
                    subject=subject,
                    body=body
                )

                sent_count += 1

                print(
                    f"Reminder sent to {reminder['student_email']}"
                )

            except Exception as email_error:
                failed_count += 1

                print(
                    f"Failed to send email to "
                    f"{reminder['student_email']}: {email_error}"
                )

        return {
            "date": tomorrow,
            "total_bookings": len(reminders),
            "emails_sent": sent_count,
            "emails_failed": failed_count
        }

    except Exception as error:
        print(f"Daily reminder task failed: {error}")
        raise

    finally:
        if conn:
            conn.close()


  
@celery.task
def generate_monthly_exam_report(month=None, year=None):

    print("Monthly examination report task started")

    conn = None

    try:
        if month is None and year is None:

            # Automatic scheduled report: previous month
            today = datetime.now(ZoneInfo("Asia/Kolkata")).date()

            first_day_this_month = today.replace(day=1)
            last_day_previous_month = first_day_this_month - timedelta(days=1)

            month = last_day_previous_month.month
            year = last_day_previous_month.year

        elif month is None or year is None:
            raise ValueError("Both month and year are required")

        month = int(month)
        year = int(year)

        if month < 1 or month > 12:
            raise ValueError("Invalid month")

        if year < 2022 or year > 2026:
            raise ValueError("Invalid year")

        start_date = datetime(year, month, 1).date().isoformat()

        if month == 12:
            end_date = datetime(year + 1, 1, 1).date().isoformat()
        else:
            end_date = datetime(year, month + 1, 1).date().isoformat()

        display_end_date = (
            datetime(year, month, 1).date().replace(
                day=1
            )
            .replace(day=28)
        )

        # Get the actual final day of the selected month
        from calendar import monthrange

        display_end_date = datetime(
            year, month, monthrange(year, month)[1]
            ).date().isoformat()

        month_name = datetime(year, month, 1).strftime("%B %Y")
        conn = get_dbconnection()

        
        # 2. Count examinations conducted
        # An examination is considered conducted when at least
        # one evaluation has been submitted during the month.
        examinations = conn.execute("""
            SELECT COUNT(DISTINCT s.examination_id)
            FROM evaluation ev
            JOIN booking_slots b
                ON b.booking_id = ev.booking_id
            JOIN examination_slots s
                ON s.id = b.slot_id
            WHERE date(ev.evaluation_date) >= ?
              AND date(ev.evaluation_date) < ?
        """, (start_date, end_date)).fetchone()[0]


        # 3. Count completed bookings
        # A submitted evaluation confirms that the booking was evaluated.
        completed_bookings = conn.execute("""
            SELECT COUNT(DISTINCT ev.booking_id)
            FROM evaluation ev
            WHERE date(ev.evaluation_date) >= ?
              AND date(ev.evaluation_date) < ?
        """, (start_date, end_date)).fetchone()[0]


        # 4. Count students evaluated
        students_evaluated = conn.execute("""
            SELECT COUNT(DISTINCT ev.student_id)
            FROM evaluation ev
            WHERE date(ev.evaluation_date) >= ?
              AND date(ev.evaluation_date) < ?
        """, (start_date, end_date)).fetchone()[0]


        # 5. Count pending evaluations
        # Include only booked/completed appointments whose date
        # has arrived and which have no submitted evaluation.
        today = datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).date().isoformat()

        pending_evaluations = conn.execute("""
            SELECT COUNT(DISTINCT b.booking_id)
            FROM booking_slots b
            JOIN examination_slots s
                ON s.id = b.slot_id
            LEFT JOIN evaluation ev
                ON ev.booking_id = b.booking_id
            WHERE b.status IN ('Booked', 'Completed')
              AND ev.id IS NULL
              AND s.slot_date >= ?
              AND s.slot_date < ?
              AND s.slot_date <= ?
        """, (start_date, end_date, today)).fetchone()[0]


        # 6. Find the five most active examiners
        # Count their actual submitted evaluations during the month.
        active_examiners = conn.execute("""
            SELECT
                u.full_name,
                COUNT(DISTINCT ev.id) AS evaluations_count
            FROM evaluation ev
            JOIN all_users u
                ON u.id = ev.examiner_id
            WHERE date(ev.evaluation_date) >= ?
              AND date(ev.evaluation_date) < ?
              AND u.role = 'examiner'
            GROUP BY ev.examiner_id, u.full_name
            ORDER BY evaluations_count DESC
            LIMIT 5
        """, (start_date, end_date)).fetchall()


        # 7. Find the Admin email address
        admin = conn.execute("""
            SELECT email
            FROM all_users
            WHERE role = 'admin'
              AND is_active = 1
            ORDER BY id
            LIMIT 1
        """).fetchone()

        if not admin:
            raise ValueError("No active Admin account found")

        admin_email = admin[0]

        # 8. Create the examiner table for the HTML report
        examiner_rows = ""

        for examiner in active_examiners:
            examiner_name = html.escape(str(examiner[0]))
            evaluation_count = examiner[1]

            examiner_rows += f"""
                <tr>
                    <td>{examiner_name}</td>
                    <td>{evaluation_count}</td>
                </tr>
            """

        if not examiner_rows:
            examiner_rows = """
                <tr>
                    <td colspan="2">No evaluations recorded</td>
                </tr>
            """

        # 9. Generate the HTML report
        report_html = f"""
        <html>
        <body>
            <h2>Monthly Examination Report</h2>

            <p>
                <strong>Report Period:</strong>
                {start_date} to {display_end_date}
            </p>

            <h3>Report Summary</h3>

            <table border="1" cellpadding="8" cellspacing="0">
                <tr>
                    <th>Report Details</th>
                    <th>Count</th>
                </tr>
                <tr>
                    <td>Examinations Conducted</td>
                    <td>{examinations}</td>
                </tr>
                <tr>
                    <td>Students Evaluated</td>
                    <td>{students_evaluated}</td>
                </tr>
                <tr>
                    <td>Completed Bookings</td>
                    <td>{completed_bookings}</td>
                </tr>
                <tr>
                    <td>Pending Evaluations</td>
                    <td>{pending_evaluations}</td>
                </tr>
            </table>

            <h3>Most Active Examiners</h3>

            <table border="1" cellpadding="8" cellspacing="0">
                <tr>
                    <th>Examiner Name</th>
                    <th>Evaluations Submitted</th>
                </tr>
                {examiner_rows}
            </table>

            <p>This report was generated automatically
            by the Examination Management Portal.</p>
        </body>
        </html>
        """

        # 10. Prepare a plain-text version
        report_body = f"""
Monthly Examination Report

Report Period: {start_date} to {display_end_date}

Examinations Conducted: {examinations}
Students Evaluated: {students_evaluated}
Completed Bookings: {completed_bookings}
Pending Evaluations: {pending_evaluations}

This report was generated automatically.
"""

        # Close the database before sending the email
        conn.close()
        conn = None

        # 11. Send the report to Admin
        send_email(
            to_email=admin_email,
            subject=f"Monthly Examination Report - {month_name}",
            body=report_body,
            html_body=report_html
        )

        print("Monthly examination report emailed successfully")

        return {
            "status": "success",
            "report_period": f"{start_date} to {display_end_date}",
            "admin_email": admin_email,
            "examinations": examinations,
            "students_evaluated": students_evaluated,
            "completed_bookings": completed_bookings,
            "pending_evaluations": pending_evaluations
        }

    except Exception as e:
        print("Monthly report generation failed:", str(e))
        raise

    finally:
        if conn is not None:
            conn.close()


@celery.task(bind=True)
def export_student_examination_history(self, student_id):

    conn = None

    try:
        print(f"CSV export started for student {student_id}")

        conn = get_dbconnection()

        # Verify that the student exists and is active
        student = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ?
              AND role = 'student'
              AND is_active = 1
        """, (student_id,)).fetchone()

        if not student:
            raise ValueError("Active student not found")

        # Fetch the student's examination history
        records = conn.execute("""
            SELECT
                b.student_id,
                e.name AS examination_name,
                c.name AS course_name,
                s.slot_date AS examination_date,
                examiner.full_name AS examiner_name,
                CASE
                    WHEN ev.is_published = 1 THEN ev.total_marks
                    ELSE ''
                END AS marks_obtained,
                b.status AS booking_status

            FROM booking_slots b

            JOIN examination_slots s
                ON b.slot_id = s.id

            JOIN examination e
                ON s.examination_id = e.id

            JOIN courses c
                ON e.course_id = c.id

            LEFT JOIN all_users examiner
                ON s.examiner_id = examiner.id

            LEFT JOIN evaluation ev
                ON ev.booking_id = b.booking_id

            WHERE b.student_id = ?

            ORDER BY s.slot_date DESC, s.Start_time DESC
        """, (student_id,)).fetchall()

        # Create the exports folder inside backend
        backend_folder = os.path.dirname(os.path.abspath(__file__))
        export_folder = os.path.join(backend_folder, "exports")
        os.makedirs(export_folder, exist_ok=True)

        # Generate a unique filename
        filename = f"student_{student_id}_{uuid.uuid4().hex}.csv"
        file_path = os.path.join(export_folder, filename)

        # Write the CSV file
        with open(file_path, "w", newline="", encoding="utf-8-sig") as csv_file:

            writer = csv.writer(csv_file)

            writer.writerow([
                "Student ID",
                "Examination Name",
                "Course",
                "Examination Date",
                "Examiner",
                "Marks Obtained",
                "Booking Status"
            ])

            for record in records:
                writer.writerow([
                    record["student_id"],
                    record["examination_name"],
                    record["course_name"],
                    record["examination_date"],
                    record["examiner_name"] or "",
                    record["marks_obtained"],
                    record["booking_status"]
                ])

        # Create a notification for the student
        conn.execute("""
            INSERT INTO notifications
            (examiner_id, student_id, title, message, is_read)
            VALUES (?, ?, ?, ?, 0)
            """, (
            None,
            student_id,
            "Examination History Export Ready",
            f"Your examination history CSV export is ready. Export ID: {self.request.id}"
            ))

        conn.commit()

        print(f"CSV export completed for student {student_id}")

        return {
            "status": "success",
            "student_id": student_id,
            "filename": filename,
            "total_records": len(records)
        }

    except Exception as error:
        if conn:
            conn.rollback()

        print(f"CSV export failed: {error}")
        raise

    finally:
        if conn:
            conn.close()
