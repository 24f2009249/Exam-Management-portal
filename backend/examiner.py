from flask import Blueprint,request,jsonify,session
from database import get_dbconnection
import sqlite3
from datetime import datetime
from crud import (
    add_new_columns,
    delete_columns,get_all_data,update_column
)
examiner_Bp = Blueprint('examiner', __name__, url_prefix='/api/examiner')


@examiner_Bp.get('/dashboard')
def examiner_dashboard():
    conn = None
    try:
        examiner_id = session.get("user_id")

        if not examiner_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        # Check whether examiner exists and is active
        examiner = conn.execute("""
            SELECT id, full_name, email
            FROM all_users
            WHERE id = ?
            AND role = 'examiner'
            AND is_active = 1
        """, (examiner_id,)).fetchone()

        if examiner is None:
            return jsonify({"error": "Examiner not found or inactive"}), 404

        # Count assigned examinations
        assigned_examinations = conn.execute("""
            SELECT COUNT(DISTINCT examination_id)
            FROM examination_slots
            WHERE examiner_id = ?
        """, (examiner_id,)).fetchone()[0]

        # Count created slots
        total_slots = conn.execute("""
            SELECT COUNT(*)
            FROM examination_slots
            WHERE examiner_id = ?
        """, (examiner_id,)).fetchone()[0]

        # Count booked students
        booked_students = conn.execute("""
            SELECT COUNT(*)
            FROM booking_slots b
            JOIN examination_slots s ON b.slot_id = s.id
            WHERE s.examiner_id = ?
            AND b.status = 'Booked'
        """, (examiner_id,)).fetchone()[0]

        # Count pending evaluations
        pending_evaluations = conn.execute("""
            SELECT COUNT(*)
            FROM booking_slots b
            JOIN examination_slots s ON b.slot_id = s.id
            LEFT JOIN evaluation ev ON ev.booking_id = b.booking_id
            WHERE s.examiner_id = ?
            AND b.status = 'Booked'
            AND ev.id IS NULL
        """, (examiner_id,)).fetchone()[0]

        # Count completed evaluations
        completed_evaluations = conn.execute("""
            SELECT COUNT(*)
            FROM evaluation
            WHERE examiner_id = ?
        """, (examiner_id,)).fetchone()[0]

        return jsonify({
            "examiner_id": examiner["id"],
            "examiner_name": examiner["full_name"],
            "email": examiner["email"],
            "assigned_examinations": assigned_examinations,
            "total_slots": total_slots,
            "booked_students": booked_students,
            "pending_evaluations": pending_evaluations,
            "completed_evaluations": completed_evaluations
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()



@examiner_Bp.post('/examination_slots')
def add_exam_slot():
    try:
        conn = get_dbconnection()
        data = request.get_json(silent=True)
        examiner_id = session.get("user_id")

        if not examiner_id or session.get("role") != "examiner":
            return jsonify({
                "error": "Please login as Examiner first"
            }), 401

        if not isinstance(data,dict):
            return jsonify({"error":"Invalid data or No data present"}),404
        
        examination_id = data.get("examination_id")
        exam = conn.execute("SELECT * FROM examination WHERE id=?",
                            (examination_id,)).fetchone()
    
        if exam is None:
            return jsonify({"error":"No record found"}),404
        if exam["status"] != "Slot Creation":
            return jsonify({
                "error": "Slot creation period is not open by Admin"
            }), 403
        
        examiner = conn.execute("SELECT * FROM all_users WHERE id=? AND role = 'examiner' AND is_active=1",
                                (examiner_id,)).fetchone()
        if examiner is None:
            return jsonify({
                "error":"No examiner is present"
            }),404
        #slot_status = ['Available','Full','Completed','Cancelled']
        examination_id = data.get("examination_id")
        slot_date=data.get("slot_date")
        Start_time=data.get("Start_time")
        end_time=data.get("end_time")
        max_capacity=data.get("max_capacity")
        created_by=data.get("created_by")
        
        if not all([examination_id, slot_date,
                    Start_time, end_time, max_capacity
        ]):
            return jsonify({"error": "All fields are required"}), 400

        if not isinstance(max_capacity, int) or isinstance(max_capacity, bool) or max_capacity <= 0:
            return jsonify({
                "error":"The max_capacity sholud be a positve integer"
            }),400
        
        from datetime import datetime

        try:
            start = datetime.strptime(Start_time, "%H:%M")
            end = datetime.strptime(end_time, "%H:%M")
        except ValueError:
            return jsonify({
                "error": "Time must be in HH:MM format"
            }), 400

        if Start_time>= end_time:
            return jsonify({
                "error":"Start time of the exam can not be greater than the End time of the exam"
            }),400

        slots_overlapping = conn.execute("""SELECT id FROM examination_slots WHERE examiner_id=? AND slot_date=? AND status != 'Cancelled' AND Start_time < ? AND end_time > ?""",
                                        (examiner_id,slot_date,Start_time,end_time)).fetchone()
        if slots_overlapping:
            return jsonify({
                "error":"Please assign different slot as Examiner is having exam at this time"
            }),409
        exam_slot_data = {
            "examination_id": examination_id,
            "examiner_id": examiner_id,
            "slot_date": slot_date,
            "start_time": Start_time,
            "end_time": end_time,
            "max_capacity": max_capacity,
            "seats_left": max_capacity,
            "status": "Available"
        }
        
        exam_slot_id = add_new_columns(conn,"examination_slots",exam_slot_data)
        session["user_id"] = examiner["id"]
        session["role"] = examiner["role"]

        return jsonify({
            "message":"Examination slot created Successfully",
            "id":exam_slot_id
        }),201
    except Exception as e:
        return jsonify({
            "error":str(e)
        }),500
    
    finally:
        if conn is not None:
            conn.close()


@examiner_Bp.get('/examination_slots')
def view_exam_slots():
    try:
        conn = get_dbconnection()

        examiner_id = session.get("user_id")

        if not examiner_id:
            return jsonify({
                "error": "Please login first"
            }), 401

        examiner = conn.execute("""
            SELECT id FROM all_users
            WHERE id = ? AND role = 'examiner' AND is_active = 1
        """, (examiner_id,)).fetchone()

        if examiner is None:
            return jsonify({
                "error": "Invalid Examiner"
            }), 403

        exam_slots = conn.execute("""
            SELECT
                s.id AS slot_id,
                s.examination_id,
                e.name AS examination_name,
                s.slot_date,
                s.Start_time,
                s.end_time,
                s.max_capacity,
                s.seats_left,
                s.status
            FROM examination_slots s
            JOIN examination e ON s.examination_id = e.id
            WHERE s.examiner_id = ?
            ORDER BY s.slot_date, s.Start_time
        """, (examiner_id,)).fetchall()

        return jsonify({
            "total_slots": len(exam_slots),
            "slots": [dict(slot) for slot in exam_slots]
        }), 200

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn is not None:
            conn.close()


# @examiner_Bp.put("/examinaton_slots/<int:examination_slots_id>")
# def update_slots(examination_slots_id):
@examiner_Bp.put("/examination_slots/<int:slot_id>")
def update_slots(slot_id):
    try:
        conn = get_dbconnection()
        data = request.get_json()
        examiner_id = session.get("user_id")
        if not examiner_id or session.get("role") != "examiner":
            return jsonify({"error": "Please login as an examiner first"}), 401
        
        if not isinstance(data,dict):
            return jsonify({"error":"No record found"}),404
        examiner = conn.execute("SELECT id FROM all_users WHERE id = ? AND role='examiner' AND is_active=1",
                                (examiner_id,)).fetchone()
        
        if examiner is None:
            return jsonify({"error": "Invalid Examiner"}), 403
        
        exam_slots = conn.execute("SELECT * FROM examination_slots WHERE id =?",
                                  (slot_id,)).fetchone()
        if exam_slots is None:
            return jsonify({
                "error":"No slots is present please create new slot first"
            }),400
        
        if exam_slots["examiner_id"] != examiner_id:
            return jsonify({
                "error": "You can update only your own slots"
            }), 403

        # Check slot status
        if exam_slots["status"] in ["Cancelled", "Completed"]:
            return jsonify({
                "error": "This slot cannot be updated"
            }), 400
        
        exam = conn.execute("""
            SELECT slot_booking_start
            FROM examination
            WHERE id = ?
        """, (exam_slots["examination_id"],)).fetchone()

        if exam is None:
            return jsonify({
                "error": "Examination not found"
            }), 404

        if exam["slot_booking_start"]:
            booking_started = conn.execute("""
                SELECT CASE
                    WHEN datetime('now', 'localtime') >= datetime(?)
                    THEN 1 ELSE 0
                END
            """, (exam["slot_booking_start"],)).fetchone()[0]

            if booking_started:
                return jsonify({
                    "error": "You cannot update slots after student booking starts"
                }), 400

        slots_columns = [
        "slot_date",
        "Start_time",
        "end_time",
        "max_capacity"
]

        update_slot = {
            key:value
            for key,value in data.items()
            if key in slots_columns
        }
        if not update_slot:
            return jsonify({
                "error":"please provide the correct feilds"
            }),400

        new_slot_date = update_slot.get("slot_date",exam_slots["slot_date"])
        new_start_time = update_slot.get("Start_time",exam_slots["Start_time"])
        new_end_time = update_slot.get("end_time",exam_slots["end_time"])
        try:
            datetime.strptime(new_slot_date, "%Y-%m-%d")
        except (ValueError, TypeError):
            return jsonify({
                "error": "Slot date must be in YYYY-MM-DD format"
            }), 400
        
        try:
            start_time = datetime.strptime(new_start_time, "%H:%M")
            end_time = datetime.strptime(new_end_time, "%H:%M")
        except (ValueError, TypeError):
            return jsonify({
                "error": "Time must be in HH:MM format"
            }), 400
        
        if start_time >= end_time:
            return jsonify({
                "error": "End time must be after start time"
            }), 400

        if new_start_time >= new_end_time:
            return jsonify({
                "error":"End must be after the Start time"
            }),400
        
        booked_count = conn.execute("""
            SELECT COUNT(*) AS total
            FROM booking_slots
            WHERE slot_id = ? AND status = 'Booked'
        """, (slot_id,)).fetchone()["total"]

        # Do not change date/time after students have booked
        date_or_time_changed = (
            new_slot_date != exam_slots["slot_date"]
            or new_start_time != exam_slots["Start_time"]
            or new_end_time != exam_slots["end_time"]
        )

        if booked_count > 0 and date_or_time_changed:
            return jsonify({
                "error": "You cannot change the date or time because students have already booked this slot"
            }), 400

        check_slot_overlap = conn.execute("""SELECT id FROM examination_slots WHERE examiner_id=? AND slot_date=? AND id != ? AND status != 'Cancelled' AND Start_time <? AND end_time>?""",
                                          (examiner_id,new_slot_date,slot_id,new_end_time,new_start_time)).fetchone()
        
        if check_slot_overlap is not None:
            return jsonify({"error":"One Examiner is getting multiple slot at same time,Please check"}),409
        
        if "max_capacity" in update_slot:
            new_max_capacity = update_slot["max_capacity"]
            if not isinstance(new_max_capacity,int) or new_max_capacity <=0:
                return jsonify({
                    "error":"Capacity must be greater than 0"
                }),400
            
            booked_count = conn.execute("""
                SELECT COUNT(*) AS total
                FROM booking_slots
                WHERE slot_id = ? AND status = 'Booked'
            """, (slot_id,)).fetchone()["total"]

            if new_max_capacity < booked_count:
                return jsonify({
                    "error": "Capacity cannot be less than already booked students"
                }), 400
            update_slot["seats_left"] = new_max_capacity - booked_count
        update_slots = update_column(conn,"examination_slots",update_slot,slot_id)

        if update_slots == 0:
            return jsonify({
                "error":"Solts was not able to update"
            }),400
        
        return jsonify({
            "message":"Examination slots updated successfully"
        }),200
    except Exception as e:
        if conn is not None:
            conn.rollback()

        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()

@examiner_Bp.get("/examinaton_slots/<int:slot_id>/students")
def view_booked_students(slot_id):
    conn = None
    try:
        # Get the logged-in examiner's ID
        examiner_id = session.get("user_id")

        if not examiner_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        # Check whether the examiner is active
        examiner = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'examiner' AND is_active = 1
        """, (examiner_id,)).fetchone()

        if not examiner:
            return jsonify({"error": "Examiner not found or not approved"}), 403

        # Check whether this slot belongs to the logged-in examiner
        slot = conn.execute("""
            SELECT id
            FROM examination_slots
            WHERE id = ? AND examiner_id = ?
        """, (slot_id, examiner_id)).fetchone()

        if not slot:
            return jsonify({"error": "Slot not found or not assigned to you"}), 404

        # Fetch students who booked this slot
        bookings = conn.execute("""
            SELECT
                b.booking_id,
                b.student_id,
                u.full_name AS student_name,
                u.email AS student_email,
                b.bookin_date,
                b.status AS booking_status,
                s.slot_date,
                s.Start_time,
                s.end_time,
                e.name AS examination_name,
                e.exam_type
            FROM booking_slots b
            JOIN all_users u ON b.student_id = u.id
            JOIN examination_slots s ON b.slot_id = s.id
            JOIN examination e ON s.examination_id = e.id
            WHERE b.slot_id = ?
              AND b.status = 'Booked'
            ORDER BY u.full_name
        """, (slot_id,)).fetchall()

        return jsonify({
            "slot_id": slot_id,
            "total_booked_students": len(bookings),
            "students": [dict(row) for row in bookings]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@examiner_Bp.get("/booked-students")
def view_all_booked_students():

    conn = None

    try:
        # 1. Get logged-in examiner ID
        examiner_id = session.get("user_id")

        if not examiner_id or session.get("role") != "examiner":
            return jsonify({
                "error": "Please login as Examiner first"
            }), 401

        conn = get_dbconnection()

        # 2. Check whether examiner is active and approved
        examiner = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ?
              AND role = 'examiner'
              AND is_active = 1
        """, (examiner_id,)).fetchone()

        if examiner is None:
            return jsonify({
                "error": "Examiner not found or not approved"
            }), 403

        # 3. Fetch all students booked in this examiner's slots
        bookings = conn.execute("""
            SELECT
                b.booking_id,
                b.student_id,
                u.full_name AS student_name,
                u.email AS student_email,
                b.bookin_date,
                b.status AS booking_status,

                s.id AS slot_id,
                s.slot_date,
                s.Start_time,
                s.end_time,

                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type

            FROM booking_slots b

            JOIN all_users u
                ON b.student_id = u.id

            JOIN examination_slots s
                ON b.slot_id = s.id

            JOIN examination e
                ON s.examination_id = e.id

            WHERE s.examiner_id = ?
              AND b.status = 'Booked'

            ORDER BY
                s.slot_date ASC,
                s.Start_time ASC,
                u.full_name ASC

        """, (examiner_id,)).fetchall()

        # 4. Return student booking details
        return jsonify({
            "message": "Booked students retrieved successfully",
            "total_booked_students": len(bookings),
            "students": [dict(row) for row in bookings]
        }), 200

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn is not None:
            conn.close()


@examiner_Bp.get("/evaluations/pending")
def pending_evaluations():

    conn = None

    try:
        examiner_id = session.get("user_id")

        if not examiner_id or session.get("role") != "examiner":
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        examiner = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'examiner' AND is_active = 1
        """, (examiner_id,)).fetchone()

        if not examiner:
            return jsonify({"error": "Examiner not found or not approved"}), 403

        pending_calculation = conn.execute("""
            SELECT
                b.booking_id,
                b.student_id,
                u.full_name AS student_name,
                u.email AS student_email,
                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type,
                s.id AS slot_id,
                s.slot_date,
                s.Start_time,
                s.end_time
            FROM booking_slots b
            JOIN all_users u ON b.student_id = u.id
            JOIN examination_slots s ON b.slot_id = s.id
            JOIN examination e ON s.examination_id = e.id
            LEFT JOIN evaluation ev
                ON ev.booking_id = b.booking_id
            WHERE s.examiner_id = ?
              AND b.status = 'Booked'
              AND ev.id IS NULL
            ORDER BY s.slot_date, s.Start_time
        """, (examiner_id,)).fetchall()

        return jsonify({
            "total_pending_evaluations": len(pending_calculation),
            "pending_evaluations": [
                dict(row) for row in pending_calculation
            ]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()

@examiner_Bp.get("/evaluation-history")
def evaluation_history():

    conn = None

    try:
        examiner_id = session.get("user_id")

        if not examiner_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        # Check whether examiner is active
        examiner = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'examiner' AND is_active = 1
        """, (examiner_id,)).fetchone()

        if not examiner:
            return jsonify({
                "error": "Examiner not found or not approved"
            }), 403

        # Fetch evaluations submitted by this examiner
        evaluations = conn.execute("""
            SELECT
                ev.id AS evaluation_id,
                b.booking_id,
                b.student_id,
                u.full_name AS student_name,
                e.name AS examination_name,
                e.exam_type,
                s.slot_date,
                s.Start_time,
                s.end_time,
                ev.total_marks,
                ev.remarks,
                ev.status AS result_status,
                ev.evaluation_date
            FROM evaluation ev
            JOIN booking_slots b
                ON ev.booking_id = b.booking_id
            JOIN all_users u
                ON b.student_id = u.id
            JOIN examination_slots s
                ON b.slot_id = s.id
            JOIN examination e
                ON s.examination_id = e.id
            WHERE ev.examiner_id = ?
            ORDER BY ev.evaluation_date DESC
        """, (examiner_id,)).fetchall()

        return jsonify({
            "total_evaluations": len(evaluations),
            "evaluations": [dict(row) for row in evaluations]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


# @examiner_Bp.post("/evaluations/<int:booking_id>")
# def submit_evaluation(booking_id):
#     conn = None
#     try:
#         examiner_id = session.get("user_id")

#         if not examiner_id:
#             return jsonify({"error": "Please login first"}), 401

#         data = request.get_json()

#         if not isinstance(data, dict):
#             return jsonify({"error": "Invalid request data"}), 400

#         marks_obtained = data.get("marks_obtained")
#         remarks = data.get("remarks")

#         if marks_obtained is None:
#             return jsonify({"error": "Marks are required"}), 400

#         conn = get_dbconnection()

#         # Check examiner approval
#         examiner = conn.execute("""
#             SELECT id
#             FROM all_users
#             WHERE id = ? AND role = 'examiner' AND is_active = 1
#         """, (examiner_id,)).fetchone()

#         if not examiner:
#             return jsonify({"error": "Examiner not found or not approved"}), 403

#         # Check whether booking belongs to this examiner
#         booking = conn.execute("""
#             SELECT
#                 b.booking_id,
#                 b.status,
#                 e.max_marks
#             FROM booking_slots b
#             JOIN examination_slots s ON b.slot_id = s.id
#             JOIN examination e ON s.examination_id = e.id
#             WHERE b.booking_id = ?
#               AND s.examiner_id = ?
#         """, (booking_id, examiner_id)).fetchone()

#         if not booking:
#             return jsonify({
#                 "error": "Booking not found or not assigned to you"
#             }), 404

#         if booking["status"] != "Booked":
#             return jsonify({
#                 "error": "This booking is not active"
#             }), 400

#         # Validate marks
#         try:
#             marks_obtained = float(marks_obtained)
#         except (ValueError, TypeError):
#             return jsonify({"error": "Marks must be numeric"}), 400

#         if marks_obtained < 0 or marks_obtained > booking["max_marks"]:
#             return jsonify({
#                 "error": "Marks must be between 0 and maximum marks"
#             }), 400

#         # Prevent duplicate evaluation
#         existing = conn.execute("""
#             SELECT booking_id
#             FROM evaluation
#             WHERE booking_id = ?
#         """, (booking_id,)).fetchone()

#         if existing:
#             return jsonify({
#                 "error": "This student has already been evaluated"
#             }), 409

#         # Save evaluation
#         conn.execute("""
#             INSERT INTO evaluation
#             (booking_id, marks_obtained, remarks, evaluation_status)
#             VALUES (?, ?, ?, 'Submitted')
#         """, (booking_id, marks_obtained, remarks))

#         conn.commit()

#         return jsonify({
#             "message": "Evaluation submitted successfully",
#             "booking_id": booking_id,
#             "marks_obtained": marks_obtained,
#             "remarks": remarks,
#             "evaluation_status": "Submitted"
#         }), 201

#     except Exception as e:
#         if conn is not None:
#             conn.rollback()

#         return jsonify({"error": str(e)}), 500

#     finally:
#         if conn is not None:
#             conn.close()


@examiner_Bp.put("/examinations/<int:examination_id>/complete")
def complete_examination(examination_id):

    conn = None

    try:
        examiner_id = session.get("user_id")

        if not examiner_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        # Check examiner approval
        examiner = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'examiner' AND is_active = 1
        """, (examiner_id,)).fetchone()

        if not examiner:
            return jsonify({
                "error": "Examiner not found or not approved"
            }), 403

        # Check whether this examination has slots assigned to examiner
        exam = conn.execute("""
            SELECT id, status
            FROM examination
            WHERE id = ?
              AND id IN (
                  SELECT examination_id
                  FROM examination_slots
                  WHERE examiner_id = ?
              )
        """, (examination_id, examiner_id)).fetchone()

        if not exam:
            return jsonify({
                "error": "Examination not found or not assigned to you"
            }), 404

        if exam["status"] == "Completed":
            return jsonify({
                "error": "Examination is already completed"
            }), 400

        # Check whether all booked students have been evaluated
        pending = conn.execute("""
            SELECT COUNT(*) AS total
            FROM booking_slots b
            JOIN examination_slots s ON b.slot_id = s.id
            LEFT JOIN evaluation ev ON ev.booking_id = b.booking_id
            WHERE s.examination_id = ?
              AND s.examiner_id = ?
              AND b.status = 'Booked'
              AND ev.booking_id IS NULL
        """, (examination_id, examiner_id)).fetchone()

        if pending["total"] > 0:
            return jsonify({
                "error": "Some students are still pending evaluation",
                "pending_count": pending["total"]
            }), 400

        # Mark examination as completed
        conn.execute("""
            UPDATE examination
            SET status = 'Completed'
            WHERE id = ?
        """, (examination_id,))

        conn.commit()

        return jsonify({
            "message": "Examination marked as completed successfully",
            "examination_id": examination_id,
            "status": "Completed"
        }), 200

    except Exception as e:
        if conn is not None:
            conn.rollback()

        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@examiner_Bp.get("/own_examination_slots")
def view_examiner_own_slots():

    conn = None

    try:
        examiner_id = session.get("user_id")

        if not examiner_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        examiner = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'examiner' AND is_active = 1
        """, (examiner_id,)).fetchone()

        if not examiner:
            return jsonify({
                "error": "Examiner not found or not approved"
            }), 403

        slots = conn.execute("""
            SELECT
                s.id AS slot_id,
                s.examination_id,
                e.name AS examination_name,
                e.exam_type,
                s.slot_date,
                s.Start_time,
                s.end_time,
                s.max_capacity,
                s.seats_left,
                s.status
            FROM examination_slots s
            JOIN examination e ON s.examination_id = e.id
            WHERE s.examiner_id = ?
            ORDER BY s.slot_date, s.Start_time
        """, (examiner_id,)).fetchall()

        return jsonify({
            "total_slots": len(slots),
            "slots": [dict(row) for row in slots]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@examiner_Bp.get("/bookings/<int:booking_id>/rubrics")
def get_booking_rubrics(booking_id):

    conn = None

    try:
        examiner_id = session.get("user_id")

        if not examiner_id or session.get("role") != "examiner":
            return jsonify({"error": "Please login as Examiner first"}), 401

        conn = get_dbconnection()

        # Check examiner approval
        examiner = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'examiner' AND is_active = 1
        """, (examiner_id,)).fetchone()

        if not examiner:
            return jsonify({"error": "Examiner not found or not approved"}), 403

        # Verify that this booking belongs to one of the examiner's slots
        booking = conn.execute("""
            SELECT
                b.booking_id,
                b.status,
                s.examination_id
            FROM booking_slots b
            JOIN examination_slots s ON b.slot_id = s.id
            WHERE b.booking_id = ?
              AND s.examiner_id = ?
        """, (booking_id, examiner_id)).fetchone()

        if not booking:
            return jsonify({
                "error": "Booking not found or not assigned to you"
            }), 404

        if booking["status"] != "Booked":
            return jsonify({"error": "This booking is not active"}), 400

        # Fetch the examination rubric
        rubrics = conn.execute("""
            SELECT
                id,
                criterion_name,
                max_marks,
                weightage,
                description
            FROM examination_rubirc
            WHERE examination_id = ?
            ORDER BY id
        """, (booking["examination_id"],)).fetchall()

        return jsonify({
            "message": "Rubrics retrieved successfully",
            "booking_id": booking_id,
            "examination_id": booking["examination_id"],
            "rubrics": [dict(row) for row in rubrics]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@examiner_Bp.post("/bookings/<int:booking_id>/evaluate")
def submit_evaluation(booking_id):
    conn = None

    try:
        examiner_id = session.get("user_id")

        if not examiner_id or session.get("role") != "examiner":
            return jsonify({"error": "Please login as Examiner first"}), 401

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON data"}), 400

        conn = get_dbconnection()

        # 1. Verify examiner
        examiner = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'examiner' AND is_active = 1
        """, (examiner_id,)).fetchone()

        if not examiner:
            return jsonify({"error": "Invalid Examiner"}), 403

        # 2. Get booking details
        booking = conn.execute("""
                SELECT
                    b.booking_id,
                    b.student_id,
                    b.status AS booking_status,
                    s.examination_id,
                    s.examiner_id,
                    e.Max_marks,
                    e.passing_percentage
                FROM booking_slots b
                JOIN examination_slots s ON b.slot_id = s.id
                JOIN examination e ON s.examination_id = e.id
                WHERE b.booking_id = ?
            """, (booking_id,)).fetchone()

        if not booking:
            return jsonify({"error": "Booking not found"}), 404

        if booking["examiner_id"] != examiner_id:
            return jsonify({
                "error": "You can evaluate only students booked in your own slots"
            }), 403

        if booking["booking_status"] != "Booked":
            return jsonify({"error": "This booking is not active"}), 400

        # 3. Get rubric criteria
        rubrics = conn.execute("""
            SELECT id, criterion_name, max_marks
            FROM examination_rubirc
            WHERE examination_id = ?
            ORDER BY id
        """, (booking["examination_id"],)).fetchall()

        if not rubrics:
            return jsonify({
                "error": "No evaluation rubric exists for this examination"
            }), 400

        # 4. Validate submitted criteria and remarks
        criteria = data.get("criteria")
        remarks = data.get("remarks")

        if not isinstance(criteria, list) or not criteria:
            return jsonify({
                "error": "Please provide marks for all rubric criteria"
            }), 400

        if not isinstance(remarks, str) or not remarks.strip():
            return jsonify({
                "error": "Evaluation remarks are required"
            }), 400

        rubric_map = {row["id"]: row for row in rubrics}
        submitted_ids = []

        for item in criteria:

            if not isinstance(item, dict):
                return jsonify({"error": "Invalid criterion data"}), 400

            rubric_id = item.get("rubric_id")
            marks = item.get("marks_obtained")

            # Ensure rubric ID is an integer
            if not isinstance(rubric_id, int) or isinstance(rubric_id, bool):
                return jsonify({"error": "Invalid rubric ID"}), 400

            if rubric_id not in rubric_map:
                return jsonify({"error": "Invalid rubric ID"}), 400

            if rubric_id in submitted_ids:
                return jsonify({
                    "error": "Duplicate rubric criterion submitted"
                }), 400

            if (
                not isinstance(marks, (int, float))
                or isinstance(marks, bool)
                or marks < 0
                or marks > rubric_map[rubric_id]["max_marks"]
            ):
                return jsonify({
                    "error": "Marks must be between 0 and the maximum marks of the criterion"
                }), 400

            submitted_ids.append(rubric_id)

        if set(submitted_ids) != set(rubric_map.keys()):
            return jsonify({
                "error": "Please evaluate every rubric criterion"
            }), 400

        # 5. Calculate marks
        total_marks = sum(
        item["marks_obtained"] for item in criteria
        )

        maximum_marks = sum(
            rubric["max_marks"] for rubric in rubrics
        )
        if abs(maximum_marks - booking["Max_marks"]) > 0.001:
            return jsonify({
                "error": "Rubric maximum marks do not match examination maximum marks"}), 400

        passing_marks = (
        booking["Max_marks"] *
        booking["passing_percentage"] / 100
        )

        result_status = (
            "Passed"
            if total_marks >= passing_marks
            else "Failed"
        )

        # 6. Prevent duplicate evaluation
        existing = conn.execute("""
            SELECT id
            FROM evaluation
            WHERE booking_id = ?
        """, (booking_id,)).fetchone()

        if existing:
            return jsonify({
                "error": "Evaluation has already been submitted"
            }), 409

        # 7. Save evaluation
        # Result classification will be added after confirming
        # the passing percentage.
        cursor = conn.execute("""
            INSERT INTO evaluation
            (
                booking_id,
                student_id,
                examiner_id,
                total_marks,
                remarks,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            booking_id,
            booking["student_id"],
            examiner_id,
            total_marks,
            remarks.strip(),
            result_status
        ))

        evaluation_id = cursor.lastrowid

        # 8. Save individual criterion marks
        for item in criteria:
            conn.execute("""
                INSERT INTO evaluation_details
                (evaluation_id, rubric_id, marks_obtained)
                VALUES (?, ?, ?)
            """, (
                evaluation_id,
                item["rubric_id"],
                item["marks_obtained"]
            ))

        conn.commit()

        return jsonify({
                "message": "Student evaluation submitted successfully",
                "evaluation_id": evaluation_id,
                "booking_id": booking_id,
                "total_marks": total_marks,
                "maximum_marks": maximum_marks,
                "passing_marks": passing_marks,
                "passing_percentage": booking["passing_percentage"],
                "result_status": result_status,
                "remarks": remarks.strip()
            }), 201

    except Exception as e:
        if conn is not None:
            conn.rollback()

        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@examiner_Bp.get('/examinations')
def view_assigned_examinations():

    conn = None

    try:
        examiner_id = session.get("user_id")

        # Check examiner login
        if not examiner_id or session.get("role") != "examiner":
            return jsonify({
                "error": "Please login as Examiner first"
            }), 401

        conn = get_dbconnection()

        # Verify examiner is active and approved
        examiner = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ?
              AND role = 'examiner'
              AND is_active = 1
        """, (examiner_id,)).fetchone()

        if examiner is None:
            return jsonify({
                "error": "Examiner not found or not approved"
            }), 403

        # Fetch examinations assigned to this examiner
        examinations = conn.execute("""
            SELECT DISTINCT
                e.id,
                e.name,
                e.exam_type,
                e.status,
                e.duration_min,
                e.max_marks,
                e.slot_creation_start,
                e.slot_creation_end,
                e.slot_booking_start,
                e.slot_booking_end

            FROM examination_examiner_assignments a

            JOIN examination e
                ON a.examination_id = e.id

            WHERE a.examiner_id = ?

            ORDER BY e.id DESC
        """, (examiner_id,)).fetchall()

        return jsonify({
            "total_examinations": len(examinations),
            "examinations": [
                dict(exam) for exam in examinations
            ]
        }), 200

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn is not None:
            conn.close()

@examiner_Bp.get("/notifications")
def examiner_notifications():

    conn = None

    try:
        examiner_id = session.get("user_id")

        if not examiner_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        examiner = conn.execute("""
            SELECT id
            FROM all_users
            WHERE id = ? AND role = 'examiner' AND is_active = 1
        """, (examiner_id,)).fetchone()

        if not examiner:
            return jsonify({"error": "Examiner not found or not approved"}), 403

        notifications = conn.execute("""
            SELECT id, title, message, is_read, created_at
            FROM notifications
            WHERE examiner_id = ?
            ORDER BY created_at DESC
        """, (examiner_id,)).fetchall()

        return jsonify({
            "total_notifications": len(notifications),
            "notifications": [dict(row) for row in notifications]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()

@examiner_Bp.get("/profile")
def examiner_profile():
    conn = None

    try:
        examiner_id = session.get("user_id")

        if not examiner_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        examiner = conn.execute("""
            SELECT
                u.id,
                u.full_name,
                u.email,
                ep.contact_details,
                ep.department,
                ep.status AS profile_status
            FROM all_users u
            LEFT JOIN examiner_profile ep
                ON u.id = ep.id
            WHERE u.id = ?
            AND u.role = 'examiner'
            AND u.is_active = 1
        """, (examiner_id,)).fetchone()

        if not examiner:
            return jsonify({
                "error": "Examiner not found or not approved"
            }), 404

        return jsonify({
            "profile": dict(examiner)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


@examiner_Bp.put("/profile")
def update_examiner_profile():

    conn = None

    try:
        examiner_id = session.get("user_id")

        if not examiner_id:
            return jsonify({
                "error": "Please login first"
            }), 401

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "Invalid profile details"
            }), 400

        contact_details = data.get("contact_details")
        department = data.get("department")

        if not all(
            isinstance(value, str) and value.strip()
            for value in [contact_details, department]
        ):
            return jsonify({
                "error": "Contact details and department are required"
            }), 400

        contact_details = contact_details.strip()
        department = department.strip()

        conn = get_dbconnection()

        examiner = conn.execute("""
            SELECT id FROM all_users
            WHERE id = ? AND role = 'examiner'
        """, (examiner_id,)).fetchone()

        if not examiner:
            return jsonify({
                "error": "Examiner not found"
            }), 404

        existing_profile = conn.execute("""
            SELECT id FROM examiner_profile
            WHERE id = ?
        """, (examiner_id,)).fetchone()

        if existing_profile:

            conn.execute("""
                UPDATE examiner_profile
                SET contact_details = ?,
                    department = ?,
                    status = 'UPDATED'
                WHERE id = ?
            """, (
                contact_details,
                department,
                examiner_id
            ))

        else:

            conn.execute("""
                INSERT INTO examiner_profile
                (id, contact_details, department, status)
                VALUES (?, ?, ?, 'UPDATED')
            """, (
                examiner_id,
                contact_details,
                department
            ))

        conn.commit()

        return jsonify({
            "message": "Examiner profile updated successfully"
        }), 200

    except Exception as e:

        if conn:
            conn.rollback()

        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn:
            conn.close()

#please remove only for testing
# @examiner_Bp.post("/test-notification")
# def test_notification():
    conn = None
    try:
        examiner_id = session.get("user_id")

        if not examiner_id:
            return jsonify({"error": "Please login first"}), 401

        conn = get_dbconnection()

        conn.execute("""
            INSERT INTO notifications (examiner_id, title, message)
            VALUES (?, ?, ?)
        """, (
            examiner_id,
            "Test Notification",
            "You have been assigned a new examination."
        ))

        conn.commit()

        return jsonify({"message": "Test notification created"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()