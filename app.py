from flask import Flask,jsonify,request,Blueprint,session
import sqlite3
from werkzeug.security import generate_password_hash,check_password_hash
import json

app = Flask(__name__)
app.secret_key = "Gaurav-8318970873"
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_HTTPONLY"] = True
from flask_cors import CORS
CORS(
    app,
    supports_credentials=True,
    origins=["http://localhost:8080"]
)
Data_base = 'Examportal_database.db'

def get_dbconnection():
    conn = sqlite3.connect("Examportal_database.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_key = ON")
    return conn

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

# CORS configuration for Vue frontend
@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "http://localhost:8080"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"

    return response

@app.route("/")
def Home():
    return jsonify({"message": "Flask app is running",
                    "status":"Success"})

@app.post("/api/student_registration")
def register_student():
    data_request = request.get_json()
    full_name = data_request.get("full_name")
    email = data_request.get("email")
    password = data_request.get("password")

    if not isinstance(data_request,dict):
        return jsonify({
            "error":"Please enter registration fields"
        }),400
        
    if not all (isinstance(value,str) and value.strip() for value in 
                [email,full_name,password]):
            return jsonify({
                 "error":"Please fill in a name,email and password accrodingly"
            }),404
    full_name = full_name.strip()
    email= email.strip().lower()
    password_hash = generate_password_hash(password)
    
#cehcking that details entered are valid or not
    if not (full_name or len(full_name) > 100) and (len(email) > 260 or "@" not in email) and (len(password)>8):
        return jsonify({
             "error":"Please Enter the valid details as mentioned above"
         })
    conn = get_dbconnection()
    try:
        conn.execute("BEGIN")
        existing = conn.execute(
            "SELECT id FROM all_users WHERE email = ?",
            (email,)).fetchone()

        if existing:
            return jsonify({
                 "error":"Please register with different email already in use"
             })
        conn.execute("""
                INSERT INTO all_users
                      (full_name,email,password_hash,role)
                    VALUES (?,?,?,'student')
                    """,(full_name,email,password_hash))

        conn.commit()
        return jsonify({
                "message":"Student registered successfully"
            }),200
    
    except sqlite3.IntegrityError:
        conn.rollback()
        return jsonify({
              "error":"Registration failed check you details"
         }),400
    except sqlite3.Error:
        conn.rollback()
        app.logger.exception("Database error during registration")
        return jsonify({
             "error":"database error is occured"
        }),500
    
    finally:
        conn.close()


@app.post('/api/student/login')
def student_login():
    conn = None

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "Please enter the following details"
            }), 400

        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return jsonify({
                "error": "Please enter the required details to login"
            }), 400

        conn = get_dbconnection()

        student = conn.execute(
            "SELECT * FROM all_users WHERE email = ? AND role = ?",
            (email, "student")
        ).fetchone()

        if student is None or not check_password_hash(
            student["password_hash"], password
        ):
            return jsonify({
                "error": "Invalid email or password"
            }), 401

        session["user_id"] = student["id"]
        session["role"] = "student"

        return jsonify({
            "message": "Student login successful"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn is not None:
            conn.close()




@app.post('/api/examiner_register')
def register_examiner():

    data_request = request.get_json(silent=True)

    if not isinstance(data_request, dict):
        return jsonify({
            "error": "Enter the registration fields correctly"
        }), 400

    full_name = data_request.get("full_name")
    email = data_request.get("email")
    password = data_request.get("password")

    if not all(
        isinstance(value, str) and value.strip()
        for value in [full_name, email, password]
    ):
        return jsonify({
            "error": "Please enter name, email and password"
        }), 400

    full_name = full_name.strip()
    email = email.strip().lower()

    if (
        len(full_name) > 100
        or len(email) > 260
        or "@" not in email
        or len(password) < 8
    ):
        return jsonify({
            "error": "Please enter valid registration details"
        }), 400

    password_hash = generate_password_hash(password)
    conn = None

    try:
        conn = get_dbconnection()
        conn.execute("BEGIN")

        existing = conn.execute("""
            SELECT id FROM all_users WHERE email = ?
        """, (email,)).fetchone()

        if existing:
            return jsonify({
                "error": "Email already in use"
            }), 409

        cursor = conn.execute("""
            INSERT INTO all_users
            (full_name, email, password_hash, role, is_active)
            VALUES (?, ?, ?, 'examiner', 0)
        """, (full_name, email, password_hash))

        examiner_id = cursor.lastrowid

        conn.execute("""
            INSERT INTO examiner_profile
            (id, contact_details, department, status)
            VALUES (?," "," ", 'PEDNING')
        """, (examiner_id,))

        conn.commit()

        return jsonify({
            "message": "Examiner registered successfully and waiting for admin approval"
        }), 201

    except sqlite3.IntegrityError as e:
        if conn:
            conn.rollback()
        return jsonify({"error": str(e)}), 400

    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


    # except sqlite3.IntegrityError:
    #     conn.rollback()
    #     return jsonify({
    #           "error":"Registration failed check you details"
    #      })
    # except sqlite3.Error:
    #     conn.rollback()
    #     app.logger.exception("Database error during registration")
    #     return jsonify({
    #          "error":"database error is occured"
    #     })
    
    # finally:
    #     conn.close()

@app.post('/api/examiner/login')
def examiner_login():
    data = request.get_json()
   
    if not data:
        return jsonify({
            "error":"No details found"
        }),400
    email= data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify({
            "error":"Please enter the details correctly"
        }),400
    
    conn = get_dbconnection()
    examiner = conn.execute("SELECT * FROM all_users WHERE email = ? AND role = ?",
                            (email,"examiner")).fetchone()
    conn.commit()
    conn.close()
    if examiner is None or not check_password_hash(examiner["password_hash"],password):
        return jsonify({
            "error":"Invalid credentials please check again"
        }),401
    if not examiner["is_active"]:
        return jsonify({
            "error":"Your account is pending for approval from Admin"
        }),402
    session["user_id"] = examiner["id"]
    session["role"] = examiner["role"]
    return jsonify({
        "message":"Examiner approved and login successfully"
    }),200

#AFTER THIS THERE IS ONLY ADMIN RELATED routes 
@app.post('/api/admin/login')
def admin_login():
    data = request.get_json()
    if not data:
        return jsonify({"error":"No details entered"}),400
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({
            "error":"Please enter the required details to login"
        }),400
    conn = get_dbconnection()
    admin = conn.execute(
        "SELECT * FROM all_users WHERE email = ? AND role = ?",
        (email,'admin')
    ).fetchone()
    conn.close()

    if admin is None or not check_password_hash(admin["password_hash"],password):
        return jsonify({"error":"Invalid Credentials of admin please retry"
        }),401
    session["user_id"] = admin["id"]
    session["role"] = admin["role"]
    return jsonify({
        "message":"Admin Login successful"
    }),200
    

#admin approval for examiner         
# @app.put('/api/admin/approve/<int:examiner_id>')
# def approve_examiner(examiner_id):
#     conn = get_dbconnection()
#     examiner = conn.execute("SELECT * FROM all_users WHERE email =?AND role=?",
#                             (examiner_id,"examiner")).fetchone()
#     if examiner is None:
#         conn.close()
#         return jsonify({
#             "error":"Examiner Not found "
#         }),404
    
#     conn.execute(
#         "UPDATE all_users SET is_active= 1 WHERE id = ? AND role = ?",
#         (examiner_id,"examiner")
#     )
#     conn.commit()
#     conn.close()

#     return jsonify({
#         "message":f"Examiner {examiner.full_name} has been approved successfully"
#     }),200

#admin can view the total no of students and and the total no of registered examiners 
# @app.get('/api/admin/allusers')
# def admin_get_all_users():
#     conn = get_dbconnection()
#     students = conn.execute("SELECT id,full_name,email,role FROM all_users WHERE email = ? AND role=?",
#                             (email,"student"))
#     student_list = [dict(students) for student in students]

#     examiners = conn.execute("SELECT id,full_name,email,role FROM all_users WHERE email=? AND role=?",
#                              (email,"examiner"))
#     examiner_list = [dict(examiners) for examiner in examiners]
#     conn.close()
#     return jsonify({
#         len(student_list),
#         student_list,
#         len(examiner_list),
#         examiner_list
#     })
@app.get('/api/admin/test-session')
def test_admin_session():
    return jsonify({
        "user_id": session.get("user_id"),
        "role": session.get("role"),
        "session_data": dict(session)
    }), 200
from admin import admin_Bp
app.register_blueprint(admin_Bp, url_prefix="/api/admin")


from student import student_Bp
app.register_blueprint(student_Bp, url_prefix="/api/student")

from examiner import examiner_Bp
app.register_blueprint(examiner_Bp, url_prefix="/api/examiner")
#first we have to create a courses table route where admin can see the all the coureses and create,edit,delete the courses from the course table
if __name__ =='__main__':
    app.run(debug=True)