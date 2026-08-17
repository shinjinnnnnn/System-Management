from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector

app = Flask(__name__)
CORS(app)  # Allows your front-end to connect to this API

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="clientManagement"
    )

# 1. View Table (HTTP GET request)
@app.route('/clients', methods=['GET'])
def get_clients():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM clients")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)

# 2. Add Client (HTTP POST request)
@app.route('/clients', methods=['POST'])
def add_client():
    data = request.json
    name = data.get("Client")
    system = data.get("System_Name")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO clients (Client, System_Name) VALUES (%s, %s)", (name, system))
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"message": "✅ Client Added Successfully"}), 201

# 3. Update Client (HTTP PUT request)
@app.route('/clients/<int:client_id>', methods=['PUT'])
def update_client(client_id):
    data = request.json
    column_name = data.get("column")
    new_value = data.get("value")

    conn = get_db_connection()
    cursor = conn.cursor()
    query = f"UPDATE clients SET `{column_name}` = %s WHERE ID = %s"
    cursor.execute(query, (new_value, client_id))
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"message": "✅ Client Updated Successfully"})

if __name__ == '__main__':
    # Binds the Python script to a specific port
    app.run(host='0.0.0.0', port=5000, debug=True)