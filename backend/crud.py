from database import get_dbconnection
import re
tables = ["courses","examination_slots","examination","examination_rubric"]

#first verify the table 
def verify_table(table):
    if table not in tables:
        return ValueError("Table does not exist")
    
#we have to write the function for adding the new columns in the table 
def verify_columns(columns):
    for column in columns:
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", column):
            raise ValueError("Invalid column Name")
        

#now we have to insert columns 
def add_new_columns(conn,table,data):
    verify_table(table)
    if not data:
        raise ValueError("Table is missing")
    columns = list(data.keys())
    verify_columns(columns)

    column_names = ",".join(columns)
    placeholders = ",".join(['?'] * len(data))


    request =f"""
    INSERT INTO {table} ({column_names})
    VALUES ({placeholders})"""

    cursor = conn.execute(request,tuple(data.values()))
    conn.commit()

    return cursor.lastrowid

def get_all_data(conn,table):
    verify_table(table)

    request = f"SELECT * FROM {table}"
    records = conn.eecute(request).fetchall()
    return [dict(records) for record in records]

#now we have to write the pdate function
def update_column(conn,table,data,record_id):
    verify_table(table)
    if not data:
        raise ValueError("No table found")
    
    columns = list(data.keys())
    verify_columns(columns)

    set_clause = ", ".join([f"{column} = ?" for column in columns])

    request = f"""
    UPDATE {table}
    SET {set_clause}
    WHERE id = ?
    """
    cursor = conn.execute(
        request,tuple(data.values()) + (record_id,)
    )
    conn.commit()
    return cursor.rowcount


#now we have to make the function to delete the records
def delete_columns(conn,table,record_id):
    verify_table(table)

    request = f"DELETE FROM {table} WHERE id = ?"
    cursor = conn.execute(request,(record_id,))
    conn.commit()
    return cursor.rowcount