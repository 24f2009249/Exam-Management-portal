from flask import Blueprint,request,jsonify,session
from database import get_dbconnection
from werkzeug.security import generate_password_hash
import sqlite3
from crud import (
    add_new_columns,
    delete_columns,get_all_data,update_column
)

admin_Bp = Blueprint("admin",__name__)

#approve the examiner 
def check_admin_login():
    admin_id = session.get("user_id")
    role = session.get("role")
    if not admin_id or role != 'admin':
        return False
    return True

@admin_Bp.get("/examiners")
def view_all_examiners():

    conn = None
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401
        conn = get_dbconnection()

        examiners = conn.execute("""
            SELECT id, full_name, email, role,
                   is_active
            FROM all_users
            WHERE role = 'examiner'
            ORDER BY id DESC
        """).fetchall()

        return jsonify({
            "total_examiners": len(examiners),
            "examiners": [dict(row) for row in examiners]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@admin_Bp.get("/examiners/pending")
def view_pending_examiners():

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        examiners = conn.execute("""
            SELECT id, full_name,email,role,is_active
            FROM all_users
            WHERE role = 'examiner'
            AND is_active = '0'
            ORDER BY id DESC
        """).fetchall()

        return jsonify({
            "total_pending": len(examiners),
            "examiners": [dict(row) for row in examiners]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@admin_Bp.put('/approve/<int:examiner_id>')
def approve_examiner(examiner_id):

    conn = None

    try:
        conn = get_dbconnection()
        print("APPROVAL FUNCTION EXECUTED")
        print("Examiner ID received:", examiner_id)

        print("Database path:", conn.execute(
            "PRAGMA database_list"
        ).fetchall())

        print("All users:", [
            dict(row) for row in conn.execute(
            "SELECT id, full_name, email, role, is_active FROM all_users"
        ).fetchall()
        ])

        # Step 1: Find the examiner
        examiner = conn.execute("""
            SELECT id, full_name, email, role, is_active
            FROM all_users
            WHERE id = ?
            AND LOWER(TRIM(role)) = 'examiner'
        """, (examiner_id,)).fetchone()

        # Step 2: Check whether examiner exists
        if examiner is None:
            return jsonify({
                "error": "Examiner not found"
            }), 404

        # Step 3: Check whether already approved
        if examiner["is_active"] == 1:
            return jsonify({
                "message": "Examiner is already approved"
            }), 200

        # Step 4: Approve examiner
        conn.execute("""
            UPDATE all_users
            SET is_active = 1
            WHERE id = ?
            AND LOWER(TRIM(role)) = 'examiner'
        """, (examiner_id,))

        conn.commit()

        return jsonify({
            "message": "Examiner approved successfully",
            "examiner_id": examiner_id,
            "is_active": 1
        }), 200

    except sqlite3.Error as e:

        if conn is not None:
            conn.rollback()

        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn is not None:
            conn.close()

# @admin_Bp.put('/approve/<int:examiner_id>')
# def approve_examiner(examiner_id):
#     try:
#         conn = get_dbconnection()
#         print("Database:", conn.execute(
#         "PRAGMA database_list").fetchall())
#         all_examiners = conn.execute("""
#             SELECT id, full_name, role, is_active
#             FROM all_users
#             """).fetchall()

#         print("Examiners in Flask database:")

#         for examiner in all_examiners:
#             print(dict(examiner))
# #this above is temporary after getting it correct remove it 

#         examiner = conn.execute("""SELECT * FROM all_users WHERE id=? AND role= 'examiner'""",
#                                 (examiner_id,)).fetchone()
#         if examiner is None:
#             return jsonify({
#                 "error":"examiner details not found"
#             }),404
        
#         if examiner["is_active"] ==1:
#             return jsonify({
#                 "message":"Examiner is approved already"
#             }),200
#         conn.execute("UPDATE all_users SET is_active=1 WHERE id =? AND role= 'examiner' """,
#                      (examiner_id,))
#         conn.commit()
#         return jsonify({
#             "message":"Examiner approved successfully",
#             "examiner_id":examiner_id,
#             "is_active":1
#         }),200
#     except Exception as e:
#         return jsonify({
#             "error":str(e)
#         }),500
#     finally:
#         if conn is not None:
#             conn.close()
#now we have to add the courses table routes so that admin can perform the following actions 

@admin_Bp.get("/examiners/<int:examiner_id>")
def view_single_examiner(examiner_id):

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        examiner = conn.execute("""
            SELECT id, full_name, email, role,
                   is_active
            FROM all_users
            WHERE id = ? AND role = 'examiner'
        """, (examiner_id,)).fetchone()

        if examiner is None:
            return jsonify({"error": "Examiner not found"}), 404

        return jsonify({
            "examiner": dict(examiner)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@admin_Bp.put("/examiners/reject_pending/<int:examiner_id>")
def reject_examiner(examiner_id):

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        examiner = conn.execute("""
            SELECT id, is_active
            FROM all_users
            WHERE id = ? AND role = 'examiner'
        """, (examiner_id,)).fetchone()

        if examiner is None:
            return jsonify({"error": "Examiner not found"}), 404

        if examiner["is_active"] == 1:
            return jsonify({
                "error": "Approved examiner cannot be rejected as a pending application"
            }), 400

        conn.execute("""
            DELETE FROM all_users
            WHERE id = ? AND role = 'examiner' AND is_active = 0
        """, (examiner_id,))

        conn.commit()

        return jsonify({
            "message": "Examiner registration rejected and account deleted successfully",
            "examiner_id": examiner_id
        }), 200

    except Exception as e:
        if conn:
            conn.rollback()

        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@admin_Bp.get("/examiners/search")
def search_examiners():

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        search_text = request.args.get("q", "").strip()

        if not search_text:
            return jsonify({"error": "Please provide a search term"}), 400

        conn = get_dbconnection()

        search_value = "%" + search_text + "%"

        examiners = conn.execute("""
            SELECT id, full_name, email, is_active
            FROM all_users
            WHERE role = 'examiner'
            AND (
                full_name LIKE ?
                OR email LIKE ?
            )
            ORDER BY id DESC
        """, (search_value, search_value)).fetchall()

        return jsonify({
            "total_results": len(examiners),
            "examiners": [dict(row) for row in examiners]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@admin_Bp.put("/examiners/deactivate_approved/<int:examiner_id>")
def deactivate_examiner(examiner_id):

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        examiner = conn.execute("""
            SELECT id, is_active
            FROM all_users
            WHERE id = ? AND role = 'examiner'
        """, (examiner_id,)).fetchone()

        if examiner is None:
            return jsonify({"error": "Examiner not found"}), 404

        if examiner["is_active"] == 0:
            return jsonify({"error": "Examiner is already inactive"}), 400

        conn.execute("""
            UPDATE all_users
            SET is_active = 0
            WHERE id = ? AND role = 'examiner'
        """, (examiner_id,))

        conn.commit()

        return jsonify({
            "message": "Examiner deactivated successfully"
        }), 200

    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@admin_Bp.get("/dashboard")
def admin_dashboard():

    if not check_admin_login():
        return jsonify({
            "error": "Admin login required"
        }), 401

    conn = None

    try:
        conn = get_dbconnection()

        dashboard = conn.execute("""
            SELECT
                (SELECT COUNT(*) FROM courses)
                    AS total_courses,

                (SELECT COUNT(*) FROM examination)
                    AS total_examinations,

                (SELECT COUNT(*) FROM all_users
                 WHERE role = 'student')
                    AS total_students,

                (SELECT COUNT(*) FROM all_users
                 WHERE role = 'examiner')
                    AS total_examiners,

                (SELECT COUNT(*) FROM examination_slots)
                    AS total_examination_slots,

                (SELECT COUNT(*) FROM booking_slots)
                    AS total_bookings
        """).fetchone()

        return jsonify({
            "message": "Admin dashboard data fetched successfully",
            "dashboard": dict(dashboard)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@admin_Bp.post('/courses')
def add_course():
    data_request = request.get_json()

    if not isinstance(data_request,dict):
        return jsonify({"error":"No data is present"}),400

    code = data_request.get("code")
    name = data_request.get("name")
    description = data_request.get("description")
    status = data_request.get("status","Active")

    if not code or not name:
        return jsonify({"error":"Please enter all the required fields"}),401
    
    statuses = ["Active","Inactive","Archived"]

    if status not in statuses:
        return jsonify({
            "error":"Status must be Active,Archived or Inactive"
        }),400
    conn = get_dbconnection()
    
    try:
        course_id = add_new_columns(conn,"courses",{
            "code":code,
            "name":name,
            "description":description,
            "status":status
        })
        return jsonify({
            "message":"Course added successfully",
            "course_id":course_id
        }),201
    except sqlite3.IntergrityError:
        return jsonify({"error":"Course code already exists"}),409
    
    finally:
        conn.close()

@admin_Bp.put('/courses/<int:course_id>')
def edit_the_columns(course_id):

    if not check_admin_login():
        return jsonify({"error": "Admin login required"}), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "No data is present"}), 400

    code = data.get("code")
    name = data.get("name")
    description = data.get("description")
    status = data.get("status", "Active")

    if not code or not name:
        return jsonify({
            "error": "Please enter all the required fields"
        }), 400

    if status not in ["Active", "Inactive", "Archived"]:
        return jsonify({
            "error": "Course status is not correct"
        }), 400

    conn = get_dbconnection()

    try:
        course = conn.execute(
            "SELECT * FROM courses WHERE id = ?",
            (course_id,)
        ).fetchone()

        if course is None:
            return jsonify({"error": "Course not found"}), 404

        if course["status"] != "Active":
            return jsonify({
                "error": "Only the Active course can be edited"
            }), 409

        update = update_column(conn, "courses", {
            "code": code,
            "name": name,
            "description": description,
            "status": status
        }, course_id)

        return jsonify({
            "message": "Course updated successfully"
        }), 200

    except sqlite3.IntegrityError:
        return jsonify({
            "error": "Course code already exists"
        }), 409

    finally:
        conn.close()
    

@admin_Bp.get("/courses")
def view_all_courses():

    conn = None
    if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401
    try:
       
        conn = get_dbconnection()

        courses = conn.execute("""
            SELECT id, code, name, description, status
            FROM courses
            ORDER BY id DESC
        """).fetchall()

        return jsonify({
            "total_courses": len(courses),
            "courses": [dict(course) for course in courses]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()

@admin_Bp.get("/courses/<int:course_id>")
def view_course_details(course_id):

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        course = conn.execute("""
            SELECT id, code, name, description, status
            FROM courses
            WHERE id = ?
        """, (course_id,)).fetchone()

        if course is None:
            return jsonify({
                "error": "Course not found"
            }), 404

        return jsonify({
            "course": dict(course)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()

#now we have to write the api for delete the columns

@admin_Bp.delete('/courses/<int:course_id>')
def delete_course_data(course_id):

    if not check_admin_login():
        return jsonify({
            "error": "Admin login required"
        }), 401

    conn = get_dbconnection()

    try:
        course = conn.execute(
            "SELECT id, status FROM courses WHERE id = ?",
            (course_id,)
        ).fetchone()

        if course is None:
            return jsonify({
                "error": "Course not found"
            }), 404

        if course["status"] == "Active":
            return jsonify({
                "error": "An Active course cannot be deleted"
            }), 400

        if course["status"] not in ["Inactive", "Archived"]:
            return jsonify({
                "error": "Course status does not match"
            }), 400

        cursor = conn.execute(
            "DELETE FROM courses WHERE id = ?",
            (course_id,)
        )

        if cursor.rowcount == 0:
            return jsonify({
                "error": "No record found"
            }), 404

        conn.commit()

        return jsonify({
            "message": "Course successfully removed"
        }), 200

    except sqlite3.IntegrityError:
        conn.rollback()
        return jsonify({
            "error": "Cannot delete this course because examinations are associated with it"
        }), 409

    except Exception as e:
        conn.rollback()
        return jsonify({
            "error": str(e)
        }), 500

    finally:
        conn.close()
@admin_Bp.put('/courses/<int:course_id>/status')
def update_course_status(course_id):

    if not check_admin_login():
        return jsonify({"error": "Admin login required"}), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "No data is present"}), 400

    status = data.get("status")

    if status not in ["Active", "Inactive", "Archived"]:
        return jsonify({"error": "Invalid course status"}), 400

    conn = get_dbconnection()

    try:
        course = conn.execute(
            "SELECT id FROM courses WHERE id = ?",
            (course_id,)
        ).fetchone()

        if course is None:
            return jsonify({"error": "Course not found"}), 404

        conn.execute(
            "UPDATE courses SET status = ? WHERE id = ?",
            (status, course_id)
        )

        conn.commit()

        return jsonify({
            "message": "Course status updated successfully",
            "status": status
        }), 200

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        conn.close()


@admin_Bp.post('/examinations')
def add_examinattion():
    data = request.get_json(silent=True)
    conn = get_dbconnection()
    try:
        data = request.get_json(silent=True)
        course_id = data.get("course_id")
        #check whether the course is exist
        course = conn.execute("SELECT * FROM courses WHERE id=?",
                          (course_id,)).fetchone()
        if course is None:
            return jsonify({"error":"Course details not found"}),404
        #only active course can be allowed

        if course["status"]!="Active":
            return jsonify({
                "error":"Only active course can be added in the examination"
            }),400

        if not isinstance(data,dict):
            return jsonify({
                "error":"Invalid record found"
            }),400
        examination_data = {
        "course_id":course_id,
        "name":data.get("name"),
        'exam_type':data.get("exam_type"),
        'duration_min': data.get("duration_min"),
        "max_marks":data.get("max_marks"),
        'status':data.get("status","Draft"),
        "slot_creation_start" : data.get("slot_creation_start"),
        "slot_creation_end" :data.get("slot_creation_end"),
        "slot_booking_start": data.get("slot_booking_start"),
        "slot_booking_end": data.get("slot_booking_end"),
        "status": "Draft",
        "created_by" : data.get("created_by"),
        "instruction" : data.get("instruction")
        }

        examination_id = add_new_columns(conn,"examination",examination_data)

        return jsonify({
            "message":"New exam added successfully",
            "id":examination_id
        }),200
    except Exception as e:
        return jsonify({
            "error":str(e)
        }),500
    
    finally:
        conn.close()
    
@admin_Bp.put('/examinations/<int:examination_id>')
def edit_exam(examination_id):
    conn = get_dbconnection()
    data_request = request.get_json()
    try:
        data_request = request.get_json()
        exam = conn.execute("SELECT * FROM examination WHERE id=?",
                            (examination_id,)).fetchone()
        
        if exam is None:
            return jsonify({"error":"No record found"}),404
        
        if "course_id" in data_request:
            course = conn.execute("SELECT * FROM courses WHERE id =?",
                                  (data_request["course_id"],)).fetchone()
            if course is None:
                return jsonify({
                    "error":"Invalid No data"
                }),404
            if course["status"] != "Active":
                return jsonify({
                    "error":"You can edit the active course only "
                }),400
        
        updating_columns = [
            "course_id",
            "name",
            "exam_type",
            "duration_min",
            "max_marks",
            "slot_creation_start",
            "slot_creation_end",
            "slot_booking_start",
            "slot_booking_end",
            "status",
            "instruction"           
        ]
        update_data_request = {
            key:value
            for key,value in data_request.items()
            if key in updating_columns        
            }
        if not update_data_request:
            return jsonify({
                "error":"No Data is present"
            }),400
        update_exam = update_column(
            conn,
            "examination",
            update_data_request,
            examination_id)

        if update_exam == 0:
            return jsonify({
                "error":"Unavilable to make the changes"
            }),400
        return jsonify({
            "message":"Examination updated successfully"
        }),200
    except Exception as e:
        return jsonify({
            "error":str(e)
        }),500
    
    finally:
        conn.close()
        

@admin_Bp.get("/examinations")
def view_all_examinations():

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        examinations = conn.execute("""
            SELECT
                e.id,
                e.course_id,
                c.code AS course_code,
                c.name AS course_name,
                e.name,
                e.exam_type,
                e.duration_min,
                e.max_marks,
                e.slot_creation_start,
                e.slot_creation_end,
                e.slot_booking_start,
                e.slot_booking_end,
                e.status,
                e.created_by
            FROM examination e
            LEFT JOIN courses c ON e.course_id = c.id
            ORDER BY e.id DESC
        """).fetchall()

        return jsonify({
            "total_examinations": len(examinations),
            "examinations": [
                dict(examination) for examination in examinations
            ]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@admin_Bp.get("/examinations/<int:examination_id>")
def view_examination_details(examination_id):

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        examination = conn.execute("""
            SELECT
                e.id,
                e.course_id,
                c.code AS course_code,
                c.name AS course_name,
                e.name,
                e.exam_type,
                e.duration_min,
                e.max_marks,
                e.slot_creation_start,
                e.slot_creation_end,
                e.slot_booking_start,
                e.slot_booking_end,
                e.status,
                e.created_by
            FROM examination e
            LEFT JOIN courses c ON e.course_id = c.id
            WHERE e.id = ?
        """, (examination_id,)).fetchone()

        if examination is None:
            return jsonify({
                "error": "Examination not found"
            }), 404

        return jsonify({
            "examination": dict(examination)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()

@admin_Bp.delete('/examinations/<int:examination_id>')
def delete_exam(examination_id):
    data = request.get_json()
    conn = get_dbconnection()
    try:
        exams = conn.execute(
            "SELECT * FROM examination WHERE id=?",
            (examination_id,)
        ).fetchone()
        if exams is None:
            return jsonify({
                "error":"No record found"
            }),400
        conn.execute("DELETE FROM examination WHERE id=?",
                     (examination_id,))
        conn.commit()
        return jsonify({
            "message":"Examination "
        }),200
    except Exception as e:
        conn.rollback()
        return jsonify({
            "error":str(e)
        }),500
    
    finally:
        conn.close()


@admin_Bp.post('/examination_rubric')
def add_exam_rubric():

    #data = request.get_json()
    try:
        data = request.get_json(silent=True)
        if not isinstance(data,dict):
            return jsonify({
                "error":"Invalid record found"
            }),400
        conn = get_dbconnection()
        examination_id = data.get("examination_id")
        #check whether the course is exist
        exam = conn.execute("SELECT * FROM examination WHERE id=?",
                          (examination_id,)).fetchone()
        if exam is None:
            return jsonify({"error":"Examination details not found"}),404

        exam_rubric_data = {
            "examination_id": examination_id,
            "criterion_name": data.get("criterion_name"),
            "max_marks": data.get("max_marks"),
            "weightage": data.get("weightage"),
            "description": data.get("description")
        }
        # Check required fields
        if not exam_rubric_data["criterion_name"] or \
           exam_rubric_data["max_marks"] is None or \
           exam_rubric_data["weightage"] is None:
            return jsonify({
                "error": "Criterion name, max marks and weightage are required"
            }), 404
        exam_rubric_id = add_new_columns(conn,"examination_rubirc",exam_rubric_data)

        return jsonify({
            "message":"Exam Rubric assigned for the Exam",
            "id":exam_rubric_id
        }),201
    except Exception as e:
        return jsonify({
            "error":str(e)
        }),500
    
    finally:
        if conn is not None:
            conn.close()


@admin_Bp.put('/examination_rubric/<int:exam_rubric_id>')
def edit_exam_rubric(exam_rubric_id):
    try:
        data_request = request.get_json()
        conn = get_dbconnection()

        if not isinstance(data_request,dict):
            return jsonify({
                "error":"No record found"
            }),401
        exam_rubric = conn.execute("SELECT * FROM examination_rubirc WHERE id =?",
                                   (exam_rubric_id,)).fetchone()
        if exam_rubric is None:
            return jsonify({"error":"No record found"}),404
        if "examination_id" in data_request:
            exam = conn.execute("SELECT * FROM examination WHERE id = ?",
                                (data_request["examination_id"],)).fetchone()
            if exam is None:
                return jsonify({
                    "error":"No exam found to make the rubric"
                }),404
            
        columns = [
            "examination_id",
            "criterion_name",
            "max_marks",
            "weightage",
            "description"
        ]

        update_rubric = {
            key:value
            for key,value in data_request.items()
            if key in columns
        }
        if not update_rubric:
            return jsonify({
                "error":"No valid feilds provided for update"
            }),400
        updating_rubric = update_column(conn,"examination_rubirc",update_rubric,exam_rubric_id)

        if updating_rubric ==0:
            return jsonify({"error":"Unable to update the rubric"}),400
        return jsonify({
            "message":"Exam Rubric updated successfully"
        }),200
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn is not None:
            conn.close()


@admin_Bp.get("/rubrics")
def view_all_rubrics():

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        rubrics = conn.execute("""
            SELECT *
            FROM examination_rubirc
            ORDER BY id DESC
        """).fetchall()

        return jsonify({
            "total_rubrics": len(rubrics),
            "rubrics": [dict(rubric) for rubric in rubrics]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@admin_Bp.get("/rubrics/<int:rubric_id>")
def view_rubric_details(rubric_id):

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        rubric = conn.execute("""
            SELECT *
            FROM examination_rubirc
            WHERE id = ?
        """, (rubric_id,)).fetchone()

        if rubric is None:
            return jsonify({
                "error": "Examination rubric not found"
            }), 404

        return jsonify({
            "rubric": dict(rubric)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()

@admin_Bp.delete('/examination_rubric/<int:exam_rubric_id>')
def delete_exam_rubric(exam_rubric_id):
    try:
        conn = get_dbconnection()
        exam_rubric = conn.execute("SELECT * FROM examination_rubirc WHERE id=?",
                                   (exam_rubric_id,)).fetchone()
        if exam_rubric is None:
            return jsonify({"error":"No exam data is present to delete"}),404
        conn.execute("DELETE FROM examination_rubirc WHERE id=?",
                                   (exam_rubric_id,)).fetchone()
        conn.commit()
        return jsonify({
            "error":"The Exam rubric was deleted successfully"
        }),200
    
    except Exception as e:
        if conn is not None:
            conn.rollback()

        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn is not None:
            conn.close()


# @admin_Bp.post('/examination_slots')
# def add_exam_slot():
    try:
        conn = get_dbconnection()
        data = request.get_json(silent=True)

        if not isinstance(data,dict):
            return jsonify({"error":"Invalid data or No data present"}),404
        
        examination_id = data.get("examination_id")
        examiner_id = data.get("examiner_id")
        exam = conn.execute("SELECT * FROM examination WHERE id=?",
                            (examination_id,)).fetchone()
        
        if exam is None:
            return jsonify({"error":"No record found"}),404

        #slot_status = ['Available','Full','Completed','Cancelled']
        examination_id = data.get("examination_id")
        examiner_id=data.get("examiner_id")
        slot_date=data.get("slot_date")
        Start_time=data.get("Start_time")
        end_time=data.get("end_time")
        max_capacity=data.get("max_capacity")
        created_by=data.get("created_by")
        
        if not all([examination_id, examiner_id, slot_date,
                    Start_time, end_time, max_capacity, created_by
        ]):
            return jsonify({"error": "All fields are required"}), 400
        
        examiner = conn.execute("SELECT * FROM all_users WHERE id=? AND role = 'examiner' AND is_active=1",
                                (examiner_id,)).fetchone()


        if examiner is None:
            return jsonify({
                "error":"No examiner is present"
            }),404

        admin = conn.execute("SELECT * FROM all_users WHERE id=? AND role ='admin'AND is_active=1",
                             (created_by,)).fetchone()
        
        if admin is None:
            return jsonify({
                "error":"Invalid Admin"
            }),400
        
        if not isinstance(max_capacity, int) or isinstance(max_capacity, bool) or max_capacity <= 0:
            return jsonify({
                "error":"The max_capacity sholud be a positve integer"
            }),400
        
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
            "status": "Available",
            "created_by": created_by
        }
        
        exam_slot_id = add_new_columns(conn,"examination_slots",exam_slot_data)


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


# @admin_Bp.get('/examination_slots')
# def slots_view():
    try:
        conn = get_dbconnection()
        data = request.get_json()
        slots = conn.execute("""
            SELECT
                s.*,
                e.name AS examination_name,
                u.full_name AS examiner_name
            FROM slots s
            JOIN examination e ON s.examination_id = e.id
            JOIN all_users u ON s.examiner_id = u.id
            ORDER BY s.slot_date, s.start_time
        """).fetchall()

        return jsonify([dict(slot) for slot in slots]), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()

# @admin_Bp.put("/examinaton_slots/<int:examination_slots_id>")
# def update_slots(examination_slots_id):
#     try:
#         conn = get_dbconnection()
#         data = request.get_json()

#         if not isinstance(data,dict):
#             return jsonify({"error":"No record found"}),404
        
#         exam_slots = conn.execute("SELECT * FROM examination_slots WHERE id =?",
#                                   (examination_slots_id,)).fetchone()
#         if exam_slots is None:
#             return jsonify({
#                 "error":"No slots is present please create new slot first"
#             }),400
#         slots_columns = [
#         "examiner_id",
#         "slot_date",
#         "Start_time",
#         "end_time",
#         "max_capacity"
# ]

#         update_slot = {
#             key:value
#             for key,value in data.items()
#             if key in slots_columns
#         }
#         if not update_slot:
#             return jsonify({
#                 "error":"please provide the correct feilds"
#             }),400
        
#         new_examiner_id = update_slot.get(
#             "examiner_id",exam_slots["examiner_id"]
#         )

#         examiner = conn.execute("""SELECT id FROM all_users WHERE id =? AND role='examiner' AND is_active=1 """,
#                                 (new_examiner_id,)).fetchone()
        
#         if examiner is None:
#             return jsonify({
#                 "error":"No examiner is present please add the examiner first"
#             }),404
        
#         new_slot_date = update_slot.get("slot_date",exam_slots["slot_date"])
#         new_start_time = update_slot.get("Start_time",exam_slots["Start_time"])
#         new_end_time = update_slot.get("end_time",exam_slots["end_time"])

#         if new_start_time >= new_end_time:
#             return jsonify({
#                 "error":"End must be after the Start time"
#             }),400
#         check_slot_overlap = conn.execute("""SELECT id FROM examination_slots WHERE examiner_id=? AND slot_date=? AND id != ? AND status != 'Cancelled' AND Start_time <? AND end_time>?""",
#                                           (new_examiner_id,new_slot_date,examination_slots_id,new_end_time,new_start_time)).fetchone()
        
#         if check_slot_overlap is not None:
#             return jsonify({"error":"One Examiner is getting multiple slot at same time,Please check"}),409
        
#         if "max_capacity" in update_slot:
#             new_max_capacity = update_slot["max_capacity"]
#             if not isinstance(new_max_capacity,int) or new_max_capacity <=0:
#                 return jsonify({
#                     "error":"Capacity must be greater than 0"
#                 }),400
#         update_slots = update_column(conn,"examination_slots",update_slot,examination_slots_id)

#         if update_slots == 0:
#             return jsonify({
#                 "error":"Solts was not able to update"
#             }),400
        
#         return jsonify({
#             "message":"Examination slots updated successfully"
#         }),200
#     except Exception as e:
#         if conn is not None:
#             conn.rollback()

#         return jsonify({"error": str(e)}), 500

#     finally:
#         if conn is not None:
#             conn.close()


@admin_Bp.delete("/examination-slots/<int:examination_slots_id>")
def delete_slot(examination_slots_id):

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        slots = conn.execute("""
            SELECT *
            FROM examination_slots
            WHERE id = ?
        """, (examination_slots_id,)).fetchone()

        if slots is None:
            return jsonify({"error": "Examination slot not found"}), 404

        # Check whether this slot has any booking records
        bookings = conn.execute("""
            SELECT booking_id
            FROM booking_slots
            WHERE slot_id = ?
        """, (examination_slots_id,)).fetchone()

        if bookings is not None:
            return jsonify({
                "error": "Cannot delete this slot because booking records exist. Cancel or reschedule the bookings instead."
            }), 400

        conn.execute("""
            DELETE FROM examination_slots
            WHERE id = ?
        """, (examination_slots_id,))

        conn.commit()

        return jsonify({
            "message": "Examination slot deleted successfully"
        }), 200

    except Exception as e:
        if conn is not None:
            conn.rollback()

        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@admin_Bp.get("/slots")
def view_all_slots():
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        slots = conn.execute("""
            SELECT
                s.id AS slot_id,
                s.examination_id,
                e.name AS examination_name,
                e.exam_type,
                s.examiner_id,
                u.full_name AS examiner_name,
                s.slot_date,
                s.Start_time,
                s.end_time,
                s.max_capacity,
                s.seats_left,
                s.status
            FROM examination_slots s
            JOIN examination e ON s.examination_id = e.id
            JOIN all_users u ON s.examiner_id = u.id
            ORDER BY s.slot_date, s.Start_time
        """).fetchall()

        return jsonify({
            "total_slots": len(slots),
            "slots": [dict(slot) for slot in slots]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if 'conn' in locals():
            conn.close()


# 6. View slots of a particular examination
@admin_Bp.get("/slots/examination/<int:examination_id>")
def view_examination_slots(examination_id):
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        exam = conn.execute("""
            SELECT id, name, status
            FROM examination
            WHERE id = ?
        """, (examination_id,)).fetchone()

        if not exam:
            return jsonify({"error": "Examination not found"}), 404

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
            ORDER BY s.slot_date, s.Start_time
        """, (examination_id,)).fetchall()

        return jsonify({
            "examination": dict(exam),
            "total_slots": len(slots),
            "slots": [dict(slot) for slot in slots]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if 'conn' in locals():
            conn.close()


# 1. Open examiner slot creation period
@admin_Bp.put("/examinations/<int:examination_id>/open-slot-creation")
def open_slot_creation(examination_id):
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        exam = conn.execute(
            "SELECT * FROM examination WHERE id = ?",
            (examination_id,)
        ).fetchone()

        if not exam:
            return jsonify({"error": "Examination not found"}), 404

        if exam["status"] in ("Booking Open", "Closed", "Completed", "Published"):
            return jsonify({
                "error": "Slot creation cannot be opened at this stage"
            }), 400

        conn.execute("""
            UPDATE examination
            SET status = 'Slot Creation'
            WHERE id = ?
        """, (examination_id,))

        conn.commit()

        return jsonify({
            "message": "Slot creation period opened successfully"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if 'conn' in locals():
            conn.close()


# 2. Close examiner slot creation period
@admin_Bp.put("/examinations/<int:examination_id>/close-slot-creation")
def close_slot_creation(examination_id):
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        exam = conn.execute(
            "SELECT * FROM examination WHERE id = ?",
            (examination_id,)
        ).fetchone()

        if not exam:
            return jsonify({"error": "Examination not found"}), 404

        if exam["status"] != "Slot Creation":
            return jsonify({
                "error": "Slot creation period is not currently open"
            }), 400

        conn.execute("""
            UPDATE examination
            SET status = 'Draft'
            WHERE id = ?
        """, (examination_id,))

        conn.commit()

        return jsonify({
            "message": "Slot creation period closed successfully"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if 'conn' in locals():
            conn.close()


@admin_Bp.put("/examinations/<int:examination_id>/reopen-slot-creation")
def reopen_slot_creation(examination_id):
    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        exam = conn.execute("""
            SELECT id, name, status
            FROM examination
            WHERE id = ?
        """, (examination_id,)).fetchone()

        if not exam:
            return jsonify({"error": "Examination not found"}), 404

        if exam["status"] != "Closed":
            return jsonify({
                "error": "Only closed examinations can be reopened"
            }), 400

        conn.execute("""
            UPDATE examination
            SET status = 'Draft'
            WHERE id = ?
        """, (examination_id,))

        conn.commit()

        return jsonify({
            "message": "Examination reopened successfully. You can now open slot creation.",
            "examination_id": examination_id
        }), 200

    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


# 3. Open student booking period
@admin_Bp.put("/examinations/<int:examination_id>/open-booking")
def open_booking(examination_id):
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        exam = conn.execute(
            "SELECT * FROM examination WHERE id = ?",
            (examination_id,)
        ).fetchone()

        if not exam:
            return jsonify({"error": "Examination not found"}), 404

        if exam["status"] != "Draft":
            return jsonify({
                "error": "Close slot creation before opening booking"
            }), 400

        slot_count = conn.execute("""
            SELECT COUNT(*) AS total
            FROM examination_slots
            WHERE examination_id = ?
              AND status != 'Cancelled'
        """, (examination_id,)).fetchone()["total"]

        if slot_count == 0:
            return jsonify({
                "error": "No examination slots have been created"
            }), 400

        conn.execute("""
            UPDATE examination
            SET status = 'Booking Open'
            WHERE id = ?
        """, (examination_id,))

        conn.commit()

        return jsonify({
            "message": "Student booking period opened successfully"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if 'conn' in locals():
            conn.close()


# 4. Close student booking period
@admin_Bp.put("/examinations/<int:examination_id>/close-booking")
def close_booking(examination_id):
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        exam = conn.execute(
            "SELECT * FROM examination WHERE id = ?",
            (examination_id,)
        ).fetchone()

        if not exam:
            return jsonify({"error": "Examination not found"}), 404

        if exam["status"] != "Booking Open":
            return jsonify({
                "error": "Student booking period is not open"
            }), 400

        conn.execute("""
            UPDATE examination
            SET status = 'Closed'
            WHERE id = ?
        """, (examination_id,))

        conn.commit()

        return jsonify({
            "message": "Student booking period closed successfully"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if 'conn' in locals():
            conn.close()

@admin_Bp.get('/bookings')
def View_all_booking():
    try:
        conn = get_dbconnection()
        all_bookings = conn.execute("""SELECT
                                    b.booking_id,b.student_id,b.slot_id,b.bookin_date,b.status AS booking_status,
                                    e.id AS examination_id,e.name AS examination_name,e.exam_type,
                                    s.slot_date,s.Start_time,s.end_time,s.status AS slot_status
                                    FROM booking_slots b
                                    JOIN examination_slots s
                                        ON b.slot_id = s.id
                                    JOIN examination e
                                        ON s.examination_id = e.id
                                    ORDER BY b.booking_id DESC """).fetchall()
        
        
        return jsonify({
            "total_bookings": len(all_bookings),
            "bookings": [dict(row) for row in all_bookings]
        }), 200

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn:
            conn.close()


@admin_Bp.get("/bookings/examination/<int:examination_id>")
def view_bookings_by_examination(examination_id):
    try:
        conn = get_dbconnection()
        exam = conn.execute("""
            SELECT id, name, exam_type
            FROM examination
            WHERE id = ?
        """, (examination_id,)).fetchone()

        if exam is None:
            return jsonify({
                "error": "Examination not found"
            }), 404

        # 2. Get all bookings for this examination
        bookings = conn.execute("""
            SELECT
                b.booking_id,b.student_id,
                u.full_name AS student_name,
                u.email AS student_email,

                b.slot_id,
                b.bookin_date,
                b.status AS booking_status,

                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type,

                s.examiner_id,
                s.slot_date,
                s.Start_time,
                s.end_time,
                s.status AS slot_status

            FROM booking_slots b

            JOIN all_users u
                ON b.student_id = u.id

            JOIN examination_slots s
                ON b.slot_id = s.id

            JOIN examination e
                ON s.examination_id = e.id

            WHERE e.id = ?

            ORDER BY b.booking_id DESC
        """, (examination_id,)).fetchall()

        # 3. Return the result
        return jsonify({
            "examination_id": exam["id"],
            "examination_name": exam["name"],
            "exam_type": exam["exam_type"],
            "total_bookings": len(bookings),
            "bookings": [dict(row) for row in bookings]
        }), 200

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn:
            conn.close()



@admin_Bp.get('/bookings/student/<int:student_id>')
def view_bookings_by_student(student_id):

    conn = None

    try:
        conn = get_dbconnection()

        # 1. Check whether the student exists
        student = conn.execute("""
            SELECT id, full_name, email, role
            FROM all_users
            WHERE id = ?
            AND role = 'student'
        """, (student_id,)).fetchone()

        if student is None:
            return jsonify({
                "error": "Student not found"
            }), 404

        # 2. Get all bookings of this student
        bookings = conn.execute("""
            SELECT
                b.booking_id,
                b.student_id,
                b.slot_id,
                b.bookin_date,
                b.status AS booking_status,

                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type,

                s.examiner_id,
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

            ORDER BY b.booking_id DESC
        """, (student_id,)).fetchall()

        # 3. Return the bookings
        return jsonify({
            "student_id": student["id"],
            "student_name": student["full_name"],
            "student_email": student["email"],
            "total_bookings": len(bookings),
            "bookings": [dict(row) for row in bookings]
        }), 200

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn:
            conn.close()


@admin_Bp.get('/bookings/status/<string:booking_status>')
def view_bookings_by_status(booking_status):

    conn = None

    try:
        conn = get_dbconnection()

        # 1. Validate booking status
        if booking_status not in ("Booked", "Cancelled"):
            return jsonify({
                "error": "Invalid booking status. Use Booked or Cancelled"
            }), 400

        # 2. Get bookings based on status
        bookings = conn.execute("""
            SELECT
                b.booking_id,
                b.student_id,
                u.full_name AS student_name,
                u.email AS student_email,

                b.slot_id,
                b.bookin_date,
                b.status AS booking_status,

                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type,

                s.examiner_id,
                s.slot_date,
                s.Start_time,
                s.end_time,
                s.status AS slot_status

            FROM booking_slots b

            JOIN all_users u
                ON b.student_id = u.id

            JOIN examination_slots s
                ON b.slot_id = s.id

            JOIN examination e
                ON s.examination_id = e.id

            WHERE b.status = ?

            ORDER BY b.booking_id DESC
        """, (booking_status,)).fetchall()

        # 3. Return filtered bookings
        return jsonify({
            "booking_status": booking_status,
            "total_bookings": len(bookings),
            "bookings": [dict(row) for row in bookings]
        }), 200

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if conn:
            conn.close()


@admin_Bp.get("/bookings/search")
def search_bookings():
    conn = None
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        search_query = request.args.get("q", "").strip()

        if not search_query:
            return jsonify({"error": "Please enter a search value"}), 400

        conn = get_dbconnection()

        search_value = f"%{search_query}%"

        bookings = conn.execute("""
            SELECT
                b.booking_id,
                b.student_id,
                u.full_name AS student_name,
                u.email AS student_email,
                b.slot_id,
                b.bookin_date AS booking_date,
                b.status AS booking_status,
                e.id AS examination_id,
                e.name AS examination_name,
                s.examiner_id,
                examiner.full_name AS examiner_name,
                s.slot_date,
                s.Start_time,
                s.end_time
            FROM booking_slots b
            JOIN all_users u ON b.student_id = u.id
            JOIN examination_slots s ON b.slot_id = s.id
            JOIN examination e ON s.examination_id = e.id
            JOIN all_users examiner ON s.examiner_id = examiner.id
            WHERE
                CAST(b.booking_id AS TEXT) LIKE ?
                OR u.full_name LIKE ?
                OR u.email LIKE ?
                OR e.name LIKE ?
                OR examiner.full_name LIKE ?
            ORDER BY b.booking_id DESC
        """, (
            search_value,
            search_value,
            search_value,
            search_value,
            search_value
        )).fetchall()

        return jsonify({
            "total_results": len(bookings),
            "bookings": [dict(booking) for booking in bookings]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()

def move_booking_to_slot(booking_id, new_slot_id, require_different_examiner):

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        if not isinstance(new_slot_id, int) or new_slot_id <= 0:
            return jsonify({"error": "Invalid new slot ID"}), 400

        conn = get_dbconnection()

        # Start transaction to prevent seat conflicts
        conn.execute("BEGIN IMMEDIATE")

        booking = conn.execute("""
            SELECT *
            FROM booking_slots
            WHERE booking_id = ?
        """, (booking_id,)).fetchone()

        if booking is None:
            return jsonify({"error": "Booking not found"}), 404

        if booking["status"] != "Booked":
            return jsonify({
                "error": "Only active bookings can be moved"
            }), 400

        old_slot = conn.execute("""
            SELECT *
            FROM examination_slots
            WHERE id = ?
        """, (booking["slot_id"],)).fetchone()

        new_slot = conn.execute("""
            SELECT *
            FROM examination_slots
            WHERE id = ?
        """, (new_slot_id,)).fetchone()

        if old_slot is None or new_slot is None:
            return jsonify({"error": "Examination slot not found"}), 404

        if old_slot["id"] == new_slot["id"]:
            return jsonify({
                "error": "Student is already booked in this slot"
            }), 400

        # Both slots must belong to the same examination
        if old_slot["examination_id"] != new_slot["examination_id"]:
            return jsonify({
                "error": "New slot must belong to the same examination"
            }), 400

        # Check examiner assignment
        if require_different_examiner:
            if old_slot["examiner_id"] == new_slot["examiner_id"]:
                return jsonify({
                    "error": "Please select a slot assigned to a different examiner"
                }), 400
        else:
            if old_slot["examiner_id"] != new_slot["examiner_id"]:
                return jsonify({
                    "error": "For rescheduling, select a slot belonging to the same examiner"
                }), 400

        # Check availability of new slot
        if new_slot["status"] != "Available" or new_slot["seats_left"] <= 0:
            return jsonify({
                "error": "The selected slot is not available"
            }), 400

        # Prevent duplicate active booking
        duplicate = conn.execute("""
            SELECT booking_id
            FROM booking_slots
            WHERE student_id = ?
            AND slot_id = ?
            AND status = 'Booked'
        """, (booking["student_id"], new_slot_id)).fetchone()

        if duplicate is not None:
            return jsonify({
                "error": "Student already has a booking in this slot"
            }), 400

        # Update the existing booking
        conn.execute("""
            UPDATE booking_slots
            SET slot_id = ?
            WHERE booking_id = ?
        """, (new_slot_id, booking_id))

        # Restore one seat in the old slot
        conn.execute("""
            UPDATE examination_slots
            SET seats_left = seats_left + 1,
                status = CASE
                    WHEN status = 'Full' THEN 'Available'
                    ELSE status
                END
            WHERE id = ?
        """, (old_slot["id"],))

        # Reduce one seat in the new slot
        conn.execute("""
            UPDATE examination_slots
            SET seats_left = seats_left - 1,
                status = CASE
                    WHEN seats_left - 1 = 0 THEN 'Full'
                    ELSE 'Available'
                END
            WHERE id = ?
        """, (new_slot_id,))

        conn.commit()

        return jsonify({
            "message": "Booking moved successfully",
            "booking_id": booking_id,
            "old_slot_id": old_slot["id"],
            "new_slot_id": new_slot_id
        }), 200

    except Exception as e:
        if conn is not None:
            conn.rollback()

        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()


@admin_Bp.put("/bookings/<int:booking_id>/reschedule")
def reschedule_booking(booking_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Please provide booking details"}), 400

    new_slot_id = data.get("new_slot_id")

    return move_booking_to_slot(
        booking_id,
        new_slot_id,
        require_different_examiner=False
    )

@admin_Bp.put("/bookings/<int:booking_id>/reassign-examiner")
def reassign_examiner(booking_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Please provide booking details"}), 400

    new_slot_id = data.get("new_slot_id")

    return move_booking_to_slot(
        booking_id,
        new_slot_id,
        require_different_examiner=True
    )


@admin_Bp.put("/examinations/<int:examination_id>/publish-results")
def publish_examination_results(examination_id):

    conn = None
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        # Check whether the examination exists
        examination = conn.execute("""
            SELECT id, name, status
            FROM examination
            WHERE id = ?
        """, (examination_id,)).fetchone()

        if examination is None:
            return jsonify({"error": "Examination not found"}), 404

        # Only completed examinations can be published
        if examination["status"] != "Completed":
            return jsonify({
                "error": "Complete the examination before publishing results"
            }), 400

        # Count active bookings
        total_bookings = conn.execute("""
            SELECT COUNT(*)
            FROM booking_slots b
            JOIN examination_slots s ON b.slot_id = s.id
            WHERE s.examination_id = ?
            AND b.status = 'Booked'
        """, (examination_id,)).fetchone()[0]

        if total_bookings == 0:
            return jsonify({
                "error": "No booked students found for this examination"
            }), 400

        # Count submitted evaluations
        submitted_evaluations = conn.execute("""
            SELECT COUNT(DISTINCT ev.booking_id)
            FROM evaluation ev
            JOIN booking_slots b
                ON ev.booking_id = b.booking_id
            JOIN examination_slots s
                ON b.slot_id = s.id
            WHERE s.examination_id = ?
            AND b.status = 'Booked'
        """, (examination_id,)).fetchone()[0]

        # Ensure every booked student has an evaluation
        if submitted_evaluations != total_bookings:
            return jsonify({
                "error": "Cannot publish results. Some evaluations are still pending",
                "total_bookings": total_bookings,
                "submitted_evaluations": submitted_evaluations,
                "pending_evaluations": total_bookings - submitted_evaluations
            }), 400

        # Publish all evaluations for this examination
        conn.execute("""
            UPDATE evaluation
            SET is_published = 1
            WHERE booking_id IN (
                SELECT b.booking_id
                FROM booking_slots b
                JOIN examination_slots s
                    ON b.slot_id = s.id
                WHERE s.examination_id = ?
                AND b.status = 'Booked'
            )
        """, (examination_id,))

        conn.commit()

        return jsonify({
            "message": "Examination results published successfully",
            "examination_id": examination_id,
            "examination_name": examination["name"],
            "total_students": total_bookings,
            "published_evaluations": submitted_evaluations,
            "is_published": True
        }), 200

    except Exception as e:
        if conn:
            conn.rollback()

        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


@admin_Bp.get("/results")
def get_all_results():

    conn = None
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        rows = conn.execute("""
            SELECT
                ev.id AS evaluation_id,
                ev.booking_id,
                student.full_name AS student_name,
                student.email AS student_email,
                examiner.full_name AS examiner_name,
                e.id AS examination_id,
                e.name AS examination_name,
                e.exam_type,
                e.Max_marks AS max_marks,
                c.name AS course_name,
                ev.total_marks,
                ev.remarks,
                ev.status AS result_status,
                ev.is_published,
                ev.evaluation_date

            FROM evaluation ev

            JOIN booking_slots b
                ON ev.booking_id = b.booking_id

            JOIN examination_slots s
                ON b.slot_id = s.id

            JOIN examination e
                ON s.examination_id = e.id

            LEFT JOIN courses c
                ON e.course_id = c.id

            LEFT JOIN all_users student
                ON ev.student_id = student.id

            LEFT JOIN all_users examiner
                ON ev.examiner_id = examiner.id

            ORDER BY ev.evaluation_date DESC
        """).fetchall()

        results = [dict(row) for row in rows]

        return jsonify({
            "message": "Examination results retrieved successfully",
            "total_evaluations": len(results),
            "results": results
        }), 200

    except Exception as e:
        print("Error retrieving results:", e)
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


@admin_Bp.get("/reports/overview")
def reports_overview():

    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        # 1. Examination statistics
        examination_stats = conn.execute("""
            SELECT
                COUNT(*) AS total_examinations,
                SUM(
                    CASE
                        WHEN status IN ('Completed', 'Published')
                        THEN 1 ELSE 0
                    END
                ) AS completed_examinations,
                SUM(
                    CASE
                        WHEN status = 'Published'
                        THEN 1 ELSE 0
                    END
                ) AS published_examinations
            FROM examination
        """).fetchone()

        # 2. Student statistics
        student_stats = conn.execute("""
            SELECT COUNT(*) AS total_students
            FROM all_users
            WHERE role = 'student'
        """).fetchone()

        # 3. Examiner statistics
        examiner_stats = conn.execute("""
            SELECT COUNT(*) AS total_examiners
            FROM all_users
            WHERE role = 'examiner'
              AND is_active = 1
        """).fetchone()

        # 4. Booking statistics
        booking_stats = conn.execute("""
            SELECT
                COUNT(*) AS total_bookings,

                SUM(
                    CASE WHEN status = 'Booked'
                    THEN 1 ELSE 0 END
                ) AS active_bookings,

                SUM(
                    CASE WHEN status = 'Cancelled'
                    THEN 1 ELSE 0 END
                ) AS cancelled_bookings

            FROM booking_slots
        """).fetchone()

        # 5. Evaluation statistics
        evaluation_stats = conn.execute("""
            SELECT
                COUNT(DISTINCT b.booking_id) AS total_booked_students,

                COUNT(DISTINCT
                    CASE
                        WHEN ev.status = 'Submitted'
                        THEN b.booking_id
                    END
                ) AS submitted_evaluations

            FROM booking_slots b

            LEFT JOIN evaluation ev
                ON ev.booking_id = b.booking_id

            WHERE b.status = 'Booked'
        """).fetchone()

        total_booked = evaluation_stats["total_booked_students"] or 0
        submitted = evaluation_stats["submitted_evaluations"] or 0

        pending = total_booked - submitted

        return jsonify({
            "message": "Reports retrieved successfully",

            "examinations": {
                "total": examination_stats["total_examinations"] or 0,
                "completed": examination_stats["completed_examinations"] or 0,
                "published": examination_stats["published_examinations"] or 0
            },

            "students": {
                "total": student_stats["total_students"] or 0
            },

            "examiners": {
                "total": examiner_stats["total_examiners"] or 0
            },

            "bookings": {
                "total": booking_stats["total_bookings"] or 0,
                "active": booking_stats["active_bookings"] or 0,
                "cancelled": booking_stats["cancelled_bookings"] or 0
            },

            "evaluations": {
                "pending": pending,
                "submitted": submitted
            }

        }), 200

    except Exception as e:
        if conn:
            conn.rollback()

        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

@admin_Bp.post("/reports/monthly/generate")
def generate_monthly_report():

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        data = request.get_json() or {}

        month = data.get("month")
        year = data.get("year")

        if not month or not year:
            return jsonify({
                "error": "Month and year are required"
            }), 400

        month = int(month)
        year = int(year)

        if month < 1 or month > 12 or year < 2022 or year > 2026:
            return jsonify({"error": "Invalid month or year"}), 400

        from tasks import generate_monthly_exam_report

        task = generate_monthly_exam_report.delay(month, year)

        return jsonify({
            "message": "Monthly report generation started",
            "task_id": task.id,
            "status": "PENDING"
        }), 202

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@admin_Bp.get("/students/count")
def total_students():

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        result = conn.execute("""
            SELECT COUNT(*) AS total_students
            FROM all_users
            WHERE role = 'student'
        """).fetchone()

        return jsonify({
            "total_students": result["total_students"]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if 'conn' in locals():
            conn.close()

@admin_Bp.get("/students/search")
def search_students():

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        search_query = request.args.get("q", "").strip()

        if not search_query:
            return jsonify({"error": "Please enter a student name or email"}), 400

        conn = get_dbconnection()

        students = conn.execute("""
            SELECT id, full_name, email, role, is_active
            FROM all_users
            WHERE role = 'student'
            AND (
                full_name LIKE ?
                OR email LIKE ?
            )
            ORDER BY full_name
        """, (f"%{search_query}%", f"%{search_query}%")).fetchall()

        return jsonify({
            "total_results": len(students),
            "students": [dict(student) for student in students]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if 'conn' in locals():
            conn.close()


@admin_Bp.get("/students")
def list_of_all_students():

    conn = None
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401
        conn = get_dbconnection()

        enroll_students = conn.execute("""
            SELECT id, full_name, email, role,
                   is_active
            FROM all_users
            WHERE role = 'student'
            ORDER BY id DESC
        """).fetchall()

        return jsonify({
            "total_students": len(enroll_students),
            "enroll_students": [dict(row) for row in enroll_students]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


@admin_Bp.get("/students/<int:student_id>")
def view_every_students(student_id):


    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        details_student = conn.execute("""
            SELECT id, full_name, email, role,
                   is_active
            FROM all_users
            WHERE id = ? AND role = 'student'
        """, (student_id,)).fetchone()

        if details_student is None:
            return jsonify({"error": "Examiner not found"}), 404

        return jsonify({
            "details": dict(details_student)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


@admin_Bp.get("/profile")
def admin_profile():
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        admin = conn.execute("""
            SELECT id, full_name, email, role, is_active
            FROM all_users
            WHERE role = 'admin'
            LIMIT 1
        """).fetchone()

        conn.close()

        if admin is None:
            return jsonify({"error": "Admin not found"}), 404

        return jsonify({
            "admin": dict(admin)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@admin_Bp.post("/examination-assignments")
def assign_examiner_to_examination():
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        data = request.get_json()

        if not data:
            return jsonify({"error": "Request body is required"}), 400

        examination_id = data.get("examination_id")
        examiner_id = data.get("examiner_id")

        if not examination_id or not examiner_id:
            return jsonify({
                "error": "examination_id and examiner_id are required"
            }), 400

        conn = get_dbconnection()

        # Check examination
        examination = conn.execute("""
            SELECT id, name
            FROM examination
            WHERE id = ?
        """, (examination_id,)).fetchone()

        if examination is None:
            conn.close()
            return jsonify({"error": "Examination not found"}), 404

        # Check examiner and approval status
        examiner = conn.execute("""
            SELECT id, full_name, role, is_active
            FROM all_users
            WHERE id = ? AND role = 'examiner'
        """, (examiner_id,)).fetchone()

        if examiner is None:
            conn.close()
            return jsonify({"error": "Examiner not found"}), 404

        if not examiner["is_active"]:
            conn.close()
            return jsonify({"error": "Examiner is not approved or active"}), 400

        # Insert assignment
        cursor = conn.execute("""
            INSERT INTO examination_examiner_assignments
            (examination_id, examiner_id)
            VALUES (?, ?)
        """, (examination_id, examiner_id))

        conn.commit()

        assignment_id = cursor.lastrowid

        conn.close()

        return jsonify({
            "message": "Examiner assigned successfully",
            "assignment_id": assignment_id,
            "examination_id": examination_id,
            "examiner_id": examiner_id
        }), 201

    except sqlite3.IntegrityError:
        return jsonify({
            "error": "This examiner is already assigned to this examination"
        }), 409

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@admin_Bp.get("/examination-assignments")
def view_examination_assignments():
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        assignments = conn.execute("""
            SELECT
                a.assignment_id,
                a.examination_id,
                e.name AS examination_name,
                a.examiner_id,
                u.full_name AS examiner_name,
                u.email AS examiner_email,
                a.assigned_at,
                a.status
            FROM examination_examiner_assignments a
            JOIN examination e
                ON a.examination_id = e.id
            JOIN all_users u
                ON a.examiner_id = u.id
            ORDER BY a.assignment_id DESC
        """).fetchall()

        result = [dict(row) for row in assignments]

        conn.close()

        return jsonify({
            "total_assignments": len(result),
            "assignments": result
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500



@admin_Bp.get("/notifications")
def get_admin_notifications():
    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        notifications = conn.execute("""
            SELECT *
            FROM notifications
            ORDER BY created_at DESC
        """).fetchall()

        return jsonify({
            "notifications": [dict(row) for row in notifications],
            "total": len(notifications)
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


@admin_Bp.put("/notifications/<int:notification_id>/read")
def mark_admin_notification_read(notification_id):
    conn = None

    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        conn = get_dbconnection()

        result = conn.execute("""
            UPDATE notifications
            SET is_read = 1
            WHERE id = ?
        """, (notification_id,))

        conn.commit()

        if result.rowcount == 0:
            return jsonify({"error": "Notification not found"}), 404

        return jsonify({
            "message": "Notification marked as read successfully"
        }), 200

    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()



@admin_Bp.get("/reports/monthly/status/<task_id>")
def monthly_report_status(task_id):
    try:
        if not check_admin_login():
            return jsonify({"error": "Admin login required"}), 401

        from celery_config import celery

        task_result = celery.AsyncResult(task_id)

        response = {
            "task_id": task_id,
            "status": task_result.status
        }

        if task_result.successful():
            response["result"] = task_result.result

        elif task_result.failed():
            response["error"] = str(task_result.result)

        return jsonify(response), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
