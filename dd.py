import psycopg2
import csv
from config import load_config

params = load_config()


def create_table():
    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS phonebook (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(100) NOT NULL,
                        phone VARCHAR(20) NOT NULL UNIQUE
                    );
                """)
                conn.commit()
                print("Table created successfully")
    except Exception as error:
        print(error)

def insert_csv(filename='contacts.csv'):
    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                with open(filename, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        cur.execute(
                            "INSERT INTO phonebook (name, phone) VALUES (%s, %s)",
                            (row['name'], row['phone'])
                        )
                conn.commit()
                print("Data from CSV added successfully")
    except Exception as error:
        print(error)

def insert_console():
    name = input("Enter contact name: ")
    phone = input("Enter phone number: ")
    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO phonebook (name, phone) VALUES (%s, %s)",
                    (name, phone)
                )
                conn.commit()
                print(f"Contact {name} added")
    except Exception as error:
        print(error)

def update_contact():
    name = input("Enter name of contact to update: ")
    new_name = input("New name (leave blank if no change): ")
    new_phone = input("New phone (leave blank if no change): ")
    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                if new_name:
                    cur.execute("UPDATE phonebook SET name=%s WHERE name=%s", (new_name, name))
                if new_phone:
                    cur.execute("UPDATE phonebook SET phone=%s WHERE name=%s", (new_phone, name))
                conn.commit()
                print(f"Contact {name} updated")
    except Exception as error:
        print(error)

def query_contacts():
    print("Filter for search:")
    print("1 - By name")
    print("2 - By phone")
    print("3 - All contacts")
    choice = input("Choose option: ")
    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                if choice == "1":
                    name = input("Enter name: ")
                    cur.execute("SELECT * FROM phonebook WHERE name=%s", (name,))
                elif choice == "2":
                    phone = input("Enter phone: ")
                    cur.execute("SELECT * FROM phonebook WHERE phone=%s", (phone,))
                else:
                    cur.execute("SELECT * FROM phonebook")
                rows = cur.fetchall()
                for row in rows:
                    print(row)
    except Exception as error:
        print(error)

def delete_contact():
    value = input("Enter name or phone to delete: ")
    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM phonebook WHERE name=%s OR phone=%s", (value, value))
                conn.commit()
                print("Contact deleted")
    except Exception as error:
        print(error)



def search_by_pattern(pattern):
    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT * FROM phonebook 
                    WHERE name ILIKE %s OR phone ILIKE %s
                """, (f"%{pattern}%", f"%{pattern}%"))
                rows = cur.fetchall()
                for row in rows:
                    print(row)
    except Exception as error:
        print("Search error:", error)

def add_or_update_user(name, phone):
    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id FROM phonebook WHERE name=%s", (name,))
                exists = cur.fetchone()
                if exists:
                    cur.execute("UPDATE phonebook SET phone=%s WHERE name=%s", (phone, name))
                    print(f"Updated phone for {name}")
                else:
                    cur.execute("INSERT INTO phonebook (name, phone) VALUES (%s, %s)", (name, phone))
                    print(f"Added new user {name}")
                conn.commit()
    except Exception as error:
        print("Error adding/updating user:", error)

def input_users_batch():
    users = []
    n = int(input("How many users to add: "))
    for i in range(1, n+1):
        name = input(f"Name {i}: ")
        phone = input(f"Phone {i}: ")
        users.append({"name": name, "phone": phone})
    return users

def add_users_batch(users):
    invalid = []
    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                for user in users:
                    name = user["name"]
                    phone = user["phone"]
                    if not phone.isdigit():
                        invalid.append(user)
                        continue
                    cur.execute("SELECT id FROM phonebook WHERE name=%s", (name,))
                    exists = cur.fetchone()
                    if exists:
                        cur.execute("UPDATE phonebook SET phone=%s WHERE name=%s", (phone, name))
                    else:
                        cur.execute("INSERT INTO phonebook (name, phone) VALUES (%s, %s)", (name, phone))
            conn.commit()
        if invalid:
            print("Invalid data:", invalid)
        else:
            print("All users added correctly")
    except Exception as error:
        print("Error in batch insertion:", error)

def input_pagination():
    limit = int(input("Limit: "))
    offset = int(input("Offset: "))
    return limit, offset

def get_page(limit, offset):
    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM phonebook ORDER BY id LIMIT %s OFFSET %s", (limit, offset))
                rows = cur.fetchall()
                for row in rows:
                    print(row)
    except Exception as error:
        print("Pagination error:", error)

def delete_user(value):
    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM phonebook WHERE name=%s OR phone=%s", (value, value))
                conn.commit()
                print(f"Deleted user {value}")
    except Exception as error:
        print("Deletion error:", error)



if __name__ == "__main__":
    create_table()

    while True:
        print("\nChoose action:")
        print("1 - Add contacts from CSV")
        print("2 - Add contact from console")
        print("3 - Update contact")
        print("4 - Query contacts")
        print("5 - Delete contact")
        print("6 - Search by pattern")
        print("7 - Add/update user")
        print("8 - Add multiple users")
        print("9 - Pagination")
        print("0 - Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            insert_csv()
        elif choice == "2":
            insert_console()
        elif choice == "3":
            update_contact()
        elif choice == "4":
            query_contacts()
        elif choice == "5":
            delete_contact()
        elif choice == "6":
            pattern = input("Enter pattern: ")
            search_by_pattern(pattern)
        elif choice == "7":
            name = input("Name: ")
            phone = input("Phone: ")
            add_or_update_user(name, phone)
        elif choice == "8":
            users = input_users_batch()
            add_users_batch(users)
        elif choice == "9":
            limit, offset = input_pagination()
            get_page(limit, offset)
        elif choice == "0":
            print("Exit...")
            break
        else:
            print("Invalid choice, try again.")
