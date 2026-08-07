import mysql.connector
from tabulate import tabulate

# Whitelist valid column names to protect against SQL Injection and typos
ALLOWED_COLUMNS = {
    "client_name",
    "company_name",
    "email",
    "contact_number",
    "system_cost",
    "coverage_cost",
    "inclusion_cost",
    "payment_method",
}


def get_db_connection():
    return mysql.connector.connect(
        host="localhost", user="root", password="", database="clientManagement"
    )


def reset_ids():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Re-sequence all existing rows starting from 1
    cursor.execute("SET @count = 0;")
    cursor.execute("UPDATE clients_details SET ID = (@count := @count + 1);")

    # Reset auto-increment counter to max(ID) + 1
    cursor.execute("ALTER TABLE clients_details AUTO_INCREMENT = 1;")

    conn.commit()
    cursor.close()
    conn.close()


def client_details():
    print("\n--- ADD CLIENT ---")
    name = input("Enter Client Full Name: ")
    company = input("Enter Client's Company: ")
    email = input("Enter Email: ")
    contactNumber = input("Enter Contact Number: ")
    systemCost = input("Enter System Cost: ")
    coverageCost = input("Enter Coverage Cost: ")
    inclusionCost = input("Enter Inclusion Cost: ")
    paymentmethod = input("Enter Payment Method: ")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO clients_details 
        (client_name, company_name, email, contact_number, system_cost, coverage_cost, inclusion_cost, payment_method) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
        (name, company, email, contactNumber, systemCost, coverageCost, inclusionCost, paymentmethod),
    )
    conn.commit()
    cursor.close()
    conn.close()
    print("Client successfully added!")


def client_edit():
    client_view()
    print("\n--- EDIT CLIENT ---")
    client_id = input("Enter Client ID to edit: ")
    editing = input("Select what you want to edit (e.g. email, contact_number): ")
    edits = [item.strip() for item in editing.split(",")]

    conn = get_db_connection()
    cursor = conn.cursor()

    for col in edits:
        if col in ALLOWED_COLUMNS:
            new_data = input(f"Enter New {col}: ")
            cursor.execute(
                f"UPDATE clients_details SET {col} = %s WHERE ID = %s",
                (new_data, client_id),
            )
        else:
            print(f"Skipped invalid column: '{col}'")

    conn.commit()
    cursor.close()
    conn.close()
    print("Client details updated!")


def client_delete():
    client_view()
    print("\n--- DELETE CLIENT ---")
    client_id = input("Enter Client ID to delete: ")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM clients_details WHERE ID = %s", (client_id,)
    )
    conn.commit()
    cursor.close()
    conn.close()

    # Re-sequence IDs after committing the deletion
    reset_ids()
    print("Client deleted successfully and IDs reordered!")


def client_view():
    print("\n--- VIEW CLIENTS ---")
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM clients_details")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    if not rows:
        print("No clients found.")
        return

    print(tabulate(rows, headers="keys", tablefmt="grid"))


# Menu Loop
choice = ""

while choice != "5":
    print("\n-------------------------")
    print("1. Add a client")
    print("2. Edit a client")
    print("3. Delete a client")
    print("4. View clients")
    print("5. Exit")
    choice = input("\nChoice: ")

    if choice == "1":
        client_details()
    elif choice == "2":
        client_edit()
    elif choice == "3":
        client_delete()
    elif choice == "4":
        client_view()
    elif choice == "5":
        print("Exiting...")
        break
    else:
        print("Invalid choice. Please try again.")