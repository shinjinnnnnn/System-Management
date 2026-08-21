from flask import Blueprint, jsonify, request
import mysql.connector

# Blueprint registered at /systems in main.py
system_bp = Blueprint("system_bp", __name__)


def get_db_connection():
    return mysql.connector.connect(
        host="localhost", user="root", password="", database="clientmanagement"
    )


# GET /systems — Health check / placeholder for future system-level routes
@system_bp.route("/", methods=["GET"])
def get_systems():
    return jsonify({
        "status": "success",
        "message": "Systems endpoint is active. Extend this module for system-level data.",
        "data": []
    }), 200