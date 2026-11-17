from flask import Blueprint,request,jsonify,session,send_file
from cache_config import get_cache, set_cache, delete_cache
from database import get_dbconnection
import sqlite3
student_Bp = Blueprint("student",__name__)
import os
@student_Bp.get("/dashboard")
def student_dashboard():

    conn = None

    try:
        # Get logged-in student ID
        student_id = session.get("user_id")

        if not student_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        # Check whether student exists and is active
        student = conn.execute("""
            SELECT id, full_name, email
            FROM all_users
            WHERE id = ? AND role = 'student' AND is_active = 1
        """, (student_id,)).fetchone()

        if not student:
            return jsonify({
                "error": "Student not found or inactive"
            }), 403

        # 1. Available examinations
        available_examinations = conn.execute("""
            SELECT
                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type,
                e.duration_min,
                e.max_marks,
                c.name AS course_name
            FROM examination e
            JOIN courses c ON e.course_id = c.id
            WHERE e.status = 'Booking Open'
        """).fetchall()

        # 2. Available slots
        available_slots = conn.execute("""
            SELECT
                s.id AS slot_id,
                s.examination_id,
                e.name AS examination_name,
                s.slot_date,
                s.Start_time,
                s.end_time,
                s.seats_left
            FROM examination_slots s
            JOIN examination e ON s.examination_id = e.id
            WHERE s.status = 'Available'
              AND s.seats_left > 0
              AND e.status = 'Booking Open'
            ORDER BY s.slot_date, s.Start_time
        """).fetchall()

        # 3. Upcoming booked examinations
        upcoming_examinations = conn.execute("""
            SELECT
                b.booking_id,
                e.name AS examination_name,
                e.exam_type,
                s.slot_date,
                s.Start_time,
                s.end_time,
                b.status AS booking_status
            FROM booking_slots b
            JOIN examination_slots s ON b.slot_id = s.id
            JOIN examination e ON s.examination_id = e.id
            WHERE b.student_id = ?
              AND b.status = 'Booked'
              AND s.slot_date >= date('now')
            ORDER BY s.slot_date, s.Start_time
        """, (student_id,)).fetchall()

        # 4. All booked examination slots / booking history
        booked_slots = conn.execute("""
            SELECT
                b.booking_id,
                e.name AS examination_name,
                e.exam_type,
                s.slot_date,
                s.Start_time,
                s.end_time,
                b.bookin_date,
                b.status AS booking_status
            FROM booking_slots b
            JOIN examination_slots s ON b.slot_id = s.id
            JOIN examination e ON s.examination_id = e.id
            WHERE b.student_id = ?
            ORDER BY s.slot_date DESC
        """, (student_id,)).fetchall()

        # 5. Published results
        # Assumes evaluation contains marks_obtained and remarks.
        # Assumes published results are identified by examination.status.
        published_results = conn.execute("""
            SELECT
                b.booking_id,
                e.id AS examination_id,
                e.name AS examination_name,
                ev.total_marks,
                ev.remarks
            FROM booking_slots b
            JOIN examination_slots s ON b.slot_id = s.id
            JOIN examination e ON s.examination_id = e.id
            JOIN evaluation ev ON ev.booking_id = b.booking_id
            WHERE b.student_id = ?
              AND e.status = 'Published'
            ORDER BY s.slot_date DESC
        """, (student_id,)).fetchall()

        return jsonify({
            "student": dict(student),
            "available_examinations": [dict(row) for row in available_examinations],
            "available_slots": [dict(row) for row in available_slots],
            "upcoming_examinations": [dict(row) for row in upcoming_examinations],
            "booked_slots": [dict(row) for row in booked_slots],
            "published_results": [dict(row) for row in published_results]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()

@student_Bp.get("/available-examinations")
def available_examinations():

    conn = None

    try:
        student_id = session.get("user_id")

        if not student_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        student = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'student' AND is_active = 1
        """, (student_id,)).fetchone()

        if not student:
            return jsonify({"error": "Student not found or inactive"}), 403

        cache_key = "available_examinations"

        cached_data = get_cache(cache_key)

        if cached_data is not None:
            return jsonify(cached_data), 200

        examinations = conn.execute("""
            SELECT
                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type,
                e.duration_min,
                e.max_marks,
                e.slot_booking_start,
                e.slot_booking_end,
                c.id AS course_id,
                c.name AS course_name,
                c.code AS course_code
            FROM examination e
            JOIN courses c ON e.course_id = c.id
            WHERE e.status = 'Booking Open'
            ORDER BY e.name
        """).fetchall()

        response_data = {
            "total_examinations": len(examinations),
            "examinations": [dict(row) for row in examinations]
        }

        # Store the result in Redis for 5 minutes
        set_cache(cache_key, response_data, expiry=300)

        return jsonify(response_data), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@student_Bp.get("/available-slots/<int:examination_id>")
def available_slots(examination_id):

    conn = None

    try:
        student_id = session.get("user_id")

        if not student_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        student = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'student' AND is_active = 1
        """, (student_id,)).fetchone()

        if not student:
            return jsonify({"error": "Student not found or inactive"}), 403

        # Check whether examination exists and booking is open
        examination = conn.execute("""
            SELECT id, name, exam_type
            FROM examination
            WHERE id = ? AND status = 'Booking Open'
        """, (examination_id,)).fetchone()

        if not examination:
            return jsonify({
                "error": "Examination not found or booking is not open"
            }), 404

                # Check Redis cache for this examination's slots
        cache_key = f"available_slots:{examination_id}"

        cached_data = get_cache(cache_key)

        if cached_data is not None:
            return jsonify(cached_data), 200

        slots = conn.execute("""
            SELECT
                s.id AS slot_id,
                s.examiner_id,
                u.full_name AS examiner_name,
                s.slot_date,
                s.Start_time,
                s.end_time,
                s.max_capacity,
                s.seats_left,
                s.status
            FROM examination_slots s
            JOIN all_users u ON s.examiner_id = u.id
            WHERE s.examination_id = ?
              AND s.status = 'Available'
              AND s.seats_left > 0
            ORDER BY s.slot_date, s.Start_time
        """, (examination_id,)).fetchall()

        response_data = {
            "examination": dict(examination),
            "total_available_slots": len(slots),
            "available_slots": [dict(row) for row in slots]
        }

        # Short expiry because seat availability changes frequently
        set_cache(cache_key, response_data, expiry=15)

        return jsonify(response_data), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@student_Bp.post('/booking_slots')
def student_booking():
    conn = None
    try:
        student_id = session.get("user_id")

        if not student_id:
            return jsonify({"error": "Please login first"}), 401

        if session.get("role") != "student":
            return jsonify({"error": "Only students can book slots"}), 403

        data = request.get_json(silent=True)

        if not data:
            return jsonify({"error": "No correct details found"}), 400

        examination_slots_id = data.get("examination_slots_id")

        if not examination_slots_id:
            return jsonify({"error": "Examination slot ID is required"}), 400

        conn = get_dbconnection()
        conn.execute("BEGIN IMMEDIATE")

        student = conn.execute("""
            SELECT id FROM all_users
            WHERE id = ? AND role = 'student' AND is_active = 1
        """, (student_id,)).fetchone()

        if student is None:
            conn.rollback()
            return jsonify({"error": "Active student not found"}), 404

        exam_slot = conn.execute("""
            SELECT
                s.id,
                s.examination_id,
                s.seats_left,
                s.status,
                e.status AS examination_status,
                e.slot_booking_start,
                e.slot_booking_end
            FROM examination_slots s
            JOIN examination e ON e.id = s.examination_id
            WHERE s.id = ?
        """, (examination_slots_id,)).fetchone()

        if exam_slot is None:
            conn.rollback()
            return jsonify({"error": "Examination slot not found"}), 404

        if exam_slot["examination_status"] != "Booking Open":
            conn.rollback()
            return jsonify({
                "error": "Student booking is not open for this examination"
            }), 400

        if not exam_slot["slot_booking_start"] or not exam_slot["slot_booking_end"]:
            conn.rollback()
            return jsonify({
                "error": "Booking dates are not configured"
            }), 400

        booking_window = conn.execute("""
            SELECT
                datetime('now', 'localtime') >= datetime(?) AS started,
                datetime('now', 'localtime') <= datetime(?) AS not_ended
        """, (
            exam_slot["slot_booking_start"],
            exam_slot["slot_booking_end"]
        )).fetchone()

        if not booking_window["started"]:
            conn.rollback()
            return jsonify({"error": "Student booking has not started yet"}), 400

        if not booking_window["not_ended"]:
            conn.rollback()
            return jsonify({"error": "Student booking period has ended"}), 400

        if exam_slot["status"] != "Available" or exam_slot["seats_left"] <= 0:
            conn.rollback()
            return jsonify({"error": "The slot is unavailable to book"}), 400

        existing_booking = conn.execute("""
            SELECT booking_id
            FROM booking_slots
            WHERE student_id = ?
              AND status = 'Booked'
              AND slot_id IN (
                  SELECT id FROM examination_slots
                  WHERE examination_id = ?
              )
        """, (student_id, exam_slot["examination_id"])).fetchone()

        if existing_booking is not None:
            conn.rollback()
            return jsonify({
                "error": "You have already booked a slot for this examination"
            }), 409

        update_slot = conn.execute("""
            UPDATE examination_slots
            SET seats_left = seats_left - 1,
                status = CASE
                    WHEN seats_left - 1 = 0 THEN 'Full'
                    ELSE 'Available'
                END
            WHERE id = ?
              AND status = 'Available'
              AND seats_left > 0
        """, (examination_slots_id,))

        if update_slot.rowcount != 1:
            conn.rollback()
            return jsonify({"error": "No seats are available"}), 409

        booking = conn.execute("""
            INSERT INTO booking_slots
                (student_id, slot_id, bookin_date, status)
            VALUES (?, ?, DATE('now'), 'Booked')
        """, (student_id, examination_slots_id))

        booking_id = booking.lastrowid

        conn.commit()
        delete_cache(f"available_slots:{exam_slot['examination_id']}")
        return jsonify({
            "message": "Examination slot booked successfully",
            "booking_id": booking_id,
            "student_id": student_id,
            "examination_slot_id": examination_slots_id
        }), 201

    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@student_Bp.post('/cancel_booked_slots/<int:booking_id>')
def cancel_booked_slots(booking_id):
    conn = None

    try:
        # Get the logged-in student from the session
        student_id = session.get("user_id")

        if not student_id:
            return jsonify({"error": "Please login first"}), 401

        if session.get("role") != "student":
            return jsonify({"error": "Only students can cancel bookings"}), 403

        conn = get_dbconnection()

        # Start a transaction to prevent simultaneous seat updates
        conn.execute("BEGIN IMMEDIATE")

        # Find this booking and verify that it belongs to this student
        booking = conn.execute("""
            SELECT booking_id, student_id, slot_id, status
            FROM booking_slots
            WHERE booking_id = ? AND student_id = ?
        """, (booking_id, student_id)).fetchone()

        if booking is None:
            conn.rollback()
            return jsonify({"error": "Booking not found"}), 404

        if booking["status"] != "Booked":
            conn.rollback()
            return jsonify({
                "error": "This booking is already cancelled or cannot be cancelled"
            }), 400

        # Get the examination slot
        exam_slot = conn.execute("""
            SELECT id, examination_id, seats_left, max_capacity, status
            FROM examination_slots
            WHERE id = ?
        """, (booking["slot_id"],)).fetchone()

        if exam_slot is None:
            conn.rollback()
            return jsonify({"error": "Examination slot not found"}), 404

        if exam_slot["status"] in ("Completed", "Cancelled"):
            conn.rollback()
            return jsonify({
                "error": "This examination slot can no longer be cancelled"
            }), 400

        # Check the examination booking deadline
        exam = conn.execute("""
            SELECT slot_booking_end
            FROM examination
            WHERE id = ?
        """, (exam_slot["examination_id"],)).fetchone()

        if exam is None:
            conn.rollback()
            return jsonify({"error": "Examination details not found"}), 404

        booking_end = exam["slot_booking_end"]

        if not booking_end:
            conn.rollback()
            return jsonify({
                "error": "Booking end date is not configured"
            }), 400

        deadline_passed = conn.execute("""
            SELECT datetime('now', 'localtime') > datetime(?)
        """, (booking_end,)).fetchone()[0]

        if deadline_passed:
            conn.rollback()
            return jsonify({
                "error": "Booking cancellation period has ended"
            }), 400

        # Mark the booking as cancelled
        update_booking = conn.execute("""
            UPDATE booking_slots
            SET status = 'Cancelled'
            WHERE booking_id = ?
              AND student_id = ?
              AND status = 'Booked'
        """, (booking_id, student_id))

        if update_booking.rowcount != 1:
            conn.rollback()
            return jsonify({
                "error": "Unable to cancel this booking"
            }), 400

        # Restore one available seat
        update_slot = conn.execute("""
            UPDATE examination_slots
            SET seats_left = seats_left + 1,
                status = CASE
                    WHEN status = 'Full' THEN 'Available'
                    ELSE status
                END
            WHERE id = ?
              AND seats_left < max_capacity
        """, (booking["slot_id"],))

        if update_slot.rowcount != 1:
            conn.rollback()
            return jsonify({
                "error": "Unable to restore the available seat"
            }), 400

        conn.commit()
        delete_cache(f"available_slots:{exam_slot['examination_id']}")

        return jsonify({
            "message": "Examination booking cancelled successfully",
            "booking_id": booking_id,
            "student_id": student_id,
            "slot_id": booking["slot_id"]
        }), 200

    except Exception as e:
        if conn:
            conn.rollback()

        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


@student_Bp.get('/bookings')
def view_my_booking():
    try:
        conn = get_dbconnection()
        student_id = session.get("user_id")

        if not student_id:
            conn.rollback()
            return jsonify({
                "error":"There no student details found"
            }),400
        students = conn.execute("SELECT id,full_name,role,is_active FROM all_users WHERE id =? AND role = 'student'",
                                (student_id,)).fetchone()
        
        if students is None:
            return jsonify({
                "error":"Student details not found"
            }),404
        
        my_booking = conn.execute("""SELECT b.booking_id,b.student_id,b.slot_id,b.bookin_date,b.status AS booking_status,
                                  e.id AS examination_id,e.name AS examination_name,e.exam_type,
                                  s.slot_date,s.Start_time,s.end_time,s.Status AS slot_status
                                FROM booking_slots b
                                JOIN examination_slots s ON b.slot_id = s.id
                                JOIN examination e ON s.examination_id = e.id
                                WHERE b.student_id =?
                                ORDER BY b.booking_id DESC""",(student_id,)).fetchall()
        
        return jsonify({
            "student_id": student_id,
            "student_name": students["full_name"],
            "total_bookings": len(my_booking),
            "bookings": [dict(row) for row in my_booking]
        }), 200

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn:
            conn.close()



@student_Bp.get("/results")
def student_results():

    conn = None

    try:
        student_id = session.get("user_id")

        if not student_id or session.get("role") != "student":
            return jsonify({"error": "Please login as a student first"}), 401

        conn = get_dbconnection()

        student = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'student' AND is_active = 1
        """, (student_id,)).fetchone()

        if not student:
            return jsonify({
                "error": "Student not found or inactive"
            }), 403

        results = conn.execute("""
            SELECT
                b.booking_id,
                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type,
                e.Max_marks AS max_marks,
                ev.total_marks,
                ev.remarks,
                ev.status AS result_status,
                ev.is_published,
                s.slot_date

            FROM booking_slots b

            JOIN examination_slots s
                ON b.slot_id = s.id

            JOIN examination e
                ON s.examination_id = e.id

            JOIN evaluation ev
                ON ev.booking_id = b.booking_id

            WHERE b.student_id = ?
              AND ev.is_published = 1

            ORDER BY s.slot_date DESC
        """, (student_id,)).fetchall()

        return jsonify({
            "total_published_results": len(results),
            "results": [dict(row) for row in results]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@student_Bp.get("/results/<int:booking_id>")
def student_result_details(booking_id):

    conn = None

    try:
        student_id = session.get("user_id")

        if not student_id or session.get("role") != "student":
            return jsonify({"error": "Please login as a student first"}), 401

        conn = get_dbconnection()

        result = conn.execute("""
    SELECT
        b.booking_id,
        e.id AS examination_id,
        e.name AS examination_name,
        c.name AS course_name,
        e.exam_type,
        e.Max_marks AS max_marks,
        ev.total_marks,
        ev.remarks,
        ev.status AS result_status,
        ev.evaluation_date,
        s.slot_date,
        s.Start_time,
        s.end_time,
        examiner.full_name AS examiner_name
    FROM booking_slots b
    JOIN examination_slots s ON b.slot_id = s.id
    JOIN examination e ON s.examination_id = e.id
    JOIN courses c ON e.course_id = c.id
    JOIN evaluation ev ON b.booking_id = ev.booking_id
    JOIN all_users examiner ON ev.examiner_id = examiner.id
    WHERE b.booking_id = ?
      AND b.student_id = ?
      AND ev.is_published = 1
""", (booking_id, student_id)).fetchone()

        if result is None:
            return jsonify({
                "error": "Published result not found"
            }), 404

        return jsonify({
            "message": "Result details retrieved successfully",
            "result": dict(result)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()



@student_Bp.get("/evaluation-remarks")
def student_evaluation_remarks():

    conn = None

    try:
        student_id = session.get("user_id")

        if not student_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        student = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'student' AND is_active = 1
        """, (student_id,)).fetchone()

        if not student:
            return jsonify({
                "error": "Student not found or inactive"
            }), 403

        remarks = conn.execute("""
            SELECT
                b.booking_id,
                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type,
                ev.total_marks,
                ev.remarks,
                ev.status,
                s.slot_date
            FROM booking_slots b
            JOIN examination_slots s ON b.slot_id = s.id
            JOIN examination e ON s.examination_id = e.id
            JOIN evaluation ev ON ev.booking_id = b.booking_id
            WHERE b.student_id = ?
              AND ev.status = 'Submitted'
              AND e.status = 'Published'
            ORDER BY s.slot_date DESC
        """, (student_id,)).fetchall()

        return jsonify({
            "total_evaluations": len(remarks),
            "evaluation_remarks": [dict(row) for row in remarks]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@student_Bp.put("/profile")
def edit_student_profile():

    conn = None

    try:
        student_id = session.get("user_id")

        if not student_id:
            return jsonify({"error": "Please login first"}), 401

        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid request data"}), 400

        full_name = data.get("full_name")
        email = data.get("email")

        if not full_name or not email:
            return jsonify({
                "error": "Full name and email are required"
            }), 400

        full_name = full_name.strip()
        email = email.strip().lower()

        if not full_name or not email:
            return jsonify({
                "error": "Full name and email cannot be empty"
            }), 400

        conn = get_dbconnection()

        # Check whether student exists and is active
        student = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'student' AND is_active = 1
        """, (student_id,)).fetchone()

        if not student:
            return jsonify({
                "error": "Student not found or inactive"
            }), 403

        # Check whether email is already used by another account
        existing_email = conn.execute("""
            SELECT id
            FROM all_users
            WHERE email = ? AND id != ?
        """, (email, student_id)).fetchone()

        if existing_email:
            return jsonify({
                "error": "This email address is already registered"
            }), 409

        # Update student profile
        conn.execute("""
            UPDATE all_users
            SET full_name = ?, email = ?
            WHERE id = ? AND role = 'student'
        """, (full_name, email, student_id))

        conn.commit()

        return jsonify({
            "message": "Student profile updated successfully",
            "student_id": student_id,
            "full_name": full_name,
            "email": email
        }), 200

    except Exception as e:
        if conn is not None:
            conn.rollback()

        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()

@student_Bp.get('/profile')
def get_student_profile():
    conn = None

    try:
        student_id = session.get('user_id')

        if not student_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        student = conn.execute("""
            SELECT
                id,
                full_name,
                email
            FROM all_users
            WHERE id = ?
            AND role = 'student'
        """, (student_id,)).fetchone()

        if not student:
            return jsonify({"error": "Student not found"}), 404

        return jsonify({
            "profile": dict(student)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@student_Bp.get("/examination-status")
def examination_status():

    conn = None

    try:
        # Get the logged-in student's ID from the session
        student_id = session.get("user_id")

        if not student_id or session.get("role") != "student":
            return jsonify({"error": "Please login as a student first"}), 401

        conn = get_dbconnection()

        # Check whether the student account is active
        student = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'student' AND is_active = 1
        """, (student_id,)).fetchone()

        if student is None:
            return jsonify({"error": "Student account not found or inactive"}), 403

        # Get the student's booked examinations and their current statuses
        records = conn.execute("""
            SELECT
                b.booking_id,
                b.status AS booking_status,
                b.bookin_date,
                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type,
                e.status AS examination_status,
                s.id AS slot_id,
                s.slot_date,
                s.Start_time,
                s.end_time,
                s.status AS slot_status
            FROM booking_slots b
            JOIN examination_slots s
                ON b.slot_id = s.id
            JOIN examination e
                ON s.examination_id = e.id
            WHERE b.student_id = ?
            ORDER BY s.slot_date DESC, s.Start_time DESC
        """, (student_id,)).fetchall()

        return jsonify({
            "total_examinations": len(records),
            "examinations": [dict(record) for record in records]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@student_Bp.get("/search-examinations")
def search_examinations():

    conn = None

    try:
        student_id = session.get("user_id")

        if not student_id or session.get("role") != "student":
            return jsonify({"error": "Please login as a student first"}), 401

        conn = get_dbconnection()

        # Verify that the student account is active
        student = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'student' AND is_active = 1
        """, (student_id,)).fetchone()

        if student is None:
            return jsonify({"error": "Student account not found or inactive"}), 403

        # Read search filters from the URL
        search_text = request.args.get("q", "").strip()
        exam_type = request.args.get("exam_type", "").strip()
        course_id = request.args.get("course_id", "").strip()

        # Build the search query
        query = """
            SELECT
                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type,
                e.duration_min,
                e.max_marks,
                e.status AS examination_status,
                c.id AS course_id,
                c.code AS course_code,
                c.name AS course_name,

                (
                    SELECT COUNT(*)
                    FROM examination_slots s
                    WHERE s.examination_id = e.id
                    AND s.status = 'Available'
                    AND s.seats_left > 0
                ) AS available_slots

            FROM examination e
            JOIN courses c ON e.course_id = c.id

            WHERE e.status = 'Booking Open'
        """

        params = []

        # Search by examination name, course name, or course code
        if search_text:
            query += """
                AND (
                    e.name LIKE ?
                    OR c.name LIKE ?
                    OR c.code LIKE ?
                    OR e.exam_type LIKE ?
                )
            """

            search_value = "%" + search_text + "%"
            params.extend([
                search_value,
                search_value,
                search_value,
                search_value
            ])

        # Filter by examination type
        if exam_type:
            query += " AND e.exam_type = ?"
            params.append(exam_type)

        # Filter by course ID
        if course_id:
            try:
                course_id = int(course_id)
            except ValueError:
                return jsonify({"error": "Course ID must be a number"}), 400

            query += " AND e.course_id = ?"
            params.append(course_id)

        query += " ORDER BY e.id DESC"

        records = conn.execute(query, tuple(params)).fetchall()

        return jsonify({
            "total_examinations": len(records),
            "examinations": [dict(record) for record in records]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


@student_Bp.get('/examination-history')
def examination_history():
    conn = None
    try:
        student_id = session.get('user_id')

        if not student_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        history = conn.execute("""
            SELECT
                e.name AS examination,
                s.slot_date AS date,
                u.full_name AS examiner,
                ev.total_marks AS marks,
                b.status AS status
            FROM booking_slots b
            JOIN examination_slots s
                ON b.slot_id = s.id
            JOIN examination e
                ON s.examination_id = e.id
            LEFT JOIN all_users u
                ON s.examiner_id = u.id
            LEFT JOIN evaluation ev
                ON ev.booking_id = b.booking_id
            WHERE b.student_id = ?
              AND b.status != 'Cancelled'
            ORDER BY s.slot_date DESC
        """, (student_id,)).fetchall()

        result = []
        for row in history:
            item = dict(row)
            if item["marks"] is None:
                item["marks"] = "Not published"
            result.append(item)

        return jsonify({
            "history": result,
            "total": len(result)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


@student_Bp.get('/notifications')
def get_student_notifications():

    conn = None

    try:
        student_id = session.get('user_id')

        if not student_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        notifications = conn.execute("""
            SELECT
                id,
                title,
                message,
                is_read,
                created_at
            FROM notifications
            WHERE student_id = ?
            ORDER BY created_at DESC
        """, (student_id,)).fetchall()

        return jsonify({
            "notifications": [dict(row) for row in notifications],
            "total": len(notifications)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@student_Bp.put('/notifications/<int:notification_id>/read')
def mark_notification_as_read(notification_id):

    conn = None

    try:
        student_id = session.get('user_id')

        if not student_id or session.get('role') != 'student':
            return jsonify({"error": "Please login as a student first"}), 401

        conn = get_dbconnection()

        notification = conn.execute("""
            SELECT id
            FROM notifications
            WHERE id = ? AND student_id = ?
        """, (notification_id, student_id)).fetchone()

        if not notification:
            return jsonify({"error": "Notification not found"}), 404

        conn.execute("""
            UPDATE notifications
            SET is_read = 1
            WHERE id = ? AND student_id = ?
        """, (notification_id, student_id))

        conn.commit()

        return jsonify({
            "message": "Notification marked as read successfully",
            "notification_id": notification_id
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

# 1. Start the CSV export task
@student_Bp.post("/export-history")
def start_history_export():

    conn = None

    try:
        student_id = session.get("user_id")

        if not student_id or session.get("role") != "student":
            return jsonify({"error": "Please login as a student first"}), 401

        conn = get_dbconnection()

        student = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ?
              AND role = 'student'
              AND is_active = 1
        """, (student_id,)).fetchone()

        if not student:
            return jsonify({"error": "Student not found or inactive"}), 403

        # Import locally to avoid unnecessary circular imports
        from tasks import export_student_examination_history

        task = export_student_examination_history.delay(student_id)

        return jsonify({
            "message": "Examination history export started",
            "task_id": task.id,
            "status": "PENDING"
        }), 202

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


# 2. Check the CSV export task status
@student_Bp.get("/export-history/status/<task_id>")
def history_export_status(task_id):

    try:
        student_id = session.get("user_id")

        if not student_id or session.get("role") != "student":
            return jsonify({"error": "Please login as a student first"}), 401

        from celery_config import celery

        task_result = celery.AsyncResult(task_id)

        response = {
            "task_id": task_id,
            "status": task_result.status
        }

        if task_result.successful():

            result = task_result.result

            # Verify that this export belongs to the logged-in student
            if not isinstance(result, dict) or str(result.get("student_id")) != str(student_id):
                return jsonify({"error": "Export not found"}), 404

            response["message"] = "CSV export is ready"
            response["total_records"] = result.get("total_records")

        elif task_result.failed():
            response["message"] = "CSV export failed"
            response["error"] = str(task_result.result)

        return jsonify(response), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# 3. Download the generated CSV file
@student_Bp.get("/export-history/download/<task_id>")
def download_history_export(task_id):

    try:
        student_id = session.get("user_id")

        if not student_id or session.get("role") != "student":
            return jsonify({"error": "Please login as a student first"}), 401

        from celery_config import celery

        task_result = celery.AsyncResult(task_id)

        if not task_result.successful():
            return jsonify({"error": "CSV export is not ready yet"}), 400

        result = task_result.result

        # Verify ownership
        if not isinstance(result, dict) or str(result.get("student_id")) != str(student_id):
            return jsonify({"error": "Export not found"}), 404

        filename = result.get("filename")

        if not filename or os.path.basename(filename) != filename:
            return jsonify({"error": "Invalid export file"}), 400

        backend_folder = os.path.dirname(os.path.abspath(__file__))
        export_folder = os.path.join(backend_folder, "exports")
        file_path = os.path.join(export_folder, filename)

        if not os.path.isfile(file_path):
            return jsonify({"error": "CSV file not found"}), 404

        return send_file(
            file_path,
            mimetype="text/csv",
            as_attachment=True,
            download_name="examination_history.csv"
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500
