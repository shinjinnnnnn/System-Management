from flask import Blueprint, jsonify, request
import mysql.connector

# Blueprint registered at /clients in main.py
client_bp = Blueprint("client_bp", __name__)

# Whitelist valid column names to protect against SQL Injection
ALLOWED_COLUMNS = {
    "client",
    "company_name",
    "modes_of_contact",
    "system_type",
    "system_name",
}


def get_db_connection():
    return mysql.connector.connect(
        host="localhost", user="root", password="", database="clientmanagement"
    )


def reset_ids():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Re-sequence all existing rows starting from 1
    cursor.execute("SET @count = 0;")
    cursor.execute("UPDATE client_details SET ID = (@count := @count + 1);")

    # Reset auto-increment counter to max(ID) + 1
    cursor.execute("ALTER TABLE client_details AUTO_INCREMENT = 1;")

    conn.commit()
    cursor.close()
    conn.close()


# GET /clients — Retrieve all client records
@client_bp.route("/", methods=["GET"])
def get_clients():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM client_details")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify({"status": "success", "data": rows}), 200


# POST /clients — Add a new client record
@client_bp.route("/", methods=["POST"])
def add_client():
    data = request.get_json() or {}

    client = data.get("client")
    company_name = data.get("company_name", "")
    modes_of_contact = data.get("modes_of_contact", "")
    system_type = data.get("system_type", "")
    system_name = data.get("system_name", "")

    if not client:
        return jsonify({"status": "error", "message": "Missing required field: client"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO client_details
        (client, company_name, modes_of_contact, system_type, system_name)
        VALUES (%s, %s, %s, %s, %s)""",
        (client, company_name, modes_of_contact, system_type, system_name),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()

    return jsonify({"status": "success", "message": "Client added", "id": new_id}), 201


# PUT /clients/<client_id> — Update one or more client attributes
@client_bp.route("/<int:client_id>", methods=["PUT"])
def update_client(client_id):
    data = request.get_json() or {}

    if not data:
        return jsonify({"status": "error", "message": "No data provided"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    updated_fields = []
    for col, value in data.items():
        if col in ALLOWED_COLUMNS:
            cursor.execute(
                f"UPDATE client_details SET {col} = %s WHERE ID = %s",
                (value, client_id),
            )
            updated_fields.append(col)

    conn.commit()
    cursor.close()
    conn.close()

    if not updated_fields:
        return jsonify({"status": "error", "message": "No valid columns provided to update"}), 400

    return jsonify({
        "status": "success",
        "message": f"Updated fields: {', '.join(updated_fields)}"
    }), 200


# DELETE /clients/<client_id> — Delete a client record and re-sequence IDs
@client_bp.route("/<int:client_id>", methods=["DELETE"])
def delete_client(client_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM client_details WHERE ID = %s", (client_id,))
    conn.commit()
    cursor.close()
    conn.close()

    # Re-sequence IDs after deletion
    reset_ids()

    return jsonify({"status": "success", "message": f"Client {client_id} deleted and IDs reordered"}), 200