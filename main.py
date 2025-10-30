import pandas as pd
import matplotlib.pyplot as plt
import sqlite3

# ---------- Database Setup ----------
def init_db():
    # Connect to database
    conn = sqlite3.connect('rental_system.db')

    # Read tables
    properties = pd.read_sql_query("SELECT * FROM properties", conn)
    tenants = pd.read_sql_query("SELECT * FROM tenants", conn)
    payments = pd.read_sql_query("SELECT * FROM payments", conn)

    # --- 🔹 Auto-update property status dynamically ---
    # Get all occupied property IDs from tenants table
    occupied_ids = tenants["property_id"].unique().tolist()

    # Update the properties DataFrame
    properties["status"] = properties["property_id"].apply(
        lambda pid: "occupied" if pid in occupied_ids else "vacant"
    )

    # Write back the updates to the database (optional)
    cursor = conn.cursor()
    for pid in properties["property_id"]:
        new_status = properties.loc[properties["property_id"] == pid, "status"].values[0]
        cursor.execute("UPDATE properties SET status = ? WHERE property_id = ?", (new_status, pid))
    conn.commit()
    conn.close()
# --- 🔹 Done updating ---


    print("✅ Database initialized successfully!")

# ---------- Menu System ----------
def main_menu():
    print("\n=== RENTAL PROPERTY MANAGEMENT SYSTEM ===")
    print("1. Add Property")
    print("2. Add Tenant")
    print("3. Record Payment")
    print("4. View All Properties")
    print("5. Show Analytics")
    print("6. Exit")


# ---------- Main App ----------
def main():
    init_db()

    while True:
        main_menu()
        choice = input("Enter choice: ")

        if choice == "1":
            add_property()
        elif choice == "2":
            add_tenant()
        elif choice == "3":
            record_payment()
        elif choice == "4":
            view_properties()
        elif choice == "5":
            show_analytics()
        elif choice == "6":
            print("Exiting... Goodbye!")
            break

        else:
            print("Invalid choice. Try again.")

# ---------- CRUD Operations ----------
def add_property():
    conn = sqlite3.connect("rental_system.db")
    cursor = conn.cursor()

    address = input("Enter property address: ")
    rent = float(input("Enter rent amount: "))

    cursor.execute("INSERT INTO properties (address, rent_amount) VALUES (?, ?)", (address, rent))
    conn.commit()
    conn.close()
    print("🏠 Property added successfully!")

def add_tenant():
    conn = sqlite3.connect("rental_system.db")
    cursor = conn.cursor()

    name = input("Enter tenant name: ")
    contact = input("Enter contact: ")
    property_id = int(input("Enter property ID to assign: "))

    cursor.execute("INSERT INTO tenants (name, contact, property_id) VALUES (?, ?, ?)", (name, contact, property_id))
    conn.commit()
    conn.close()
    print("👤 Tenant added successfully!")

def record_payment():
    conn = sqlite3.connect("rental_system.db")
    cursor = conn.cursor()

    tenant_id = int(input("Enter tenant ID: "))
    amount = float(input("Enter payment amount: "))
    date = input("Enter payment date (YYYY-MM-DD): ")

    cursor.execute("INSERT INTO payments (tenant_id, amount_paid, payment_date) VALUES (?, ?, ?)", (tenant_id, amount, date))
    conn.commit()
    conn.close()
    print("💰 Payment recorded successfully!")

def view_properties():
    conn = sqlite3.connect("rental_system.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM properties")
    rows = cursor.fetchall()

    print("\n=== All Properties ===")
    for row in rows:
        print(row)
    conn.close()
def show_analytics():
    conn = sqlite3.connect("rental_system.db")

    # Load tables into pandas DataFrames
    properties = pd.read_sql_query("SELECT * FROM properties", conn)
    tenants = pd.read_sql_query("SELECT * FROM tenants", conn)
    payments = pd.read_sql_query("SELECT * FROM payments", conn)
    conn.close()

    print("\n=== RENTAL ANALYTICS ===")

    # ---- 1. Total rent collected ----
    total_rent = payments["amount_paid"].sum()
    print(f"💰 Total Rent Collected: ₹{total_rent}")

    # ---- 2. Number of properties ----
    total_properties = len(properties)
    print(f"🏠 Total Properties: {total_properties}")

    # ---- 3. Occupied vs Vacant ----
    occupied = tenants["property_id"].nunique()
    vacant = total_properties - occupied
    print(f"📊 Occupied: {occupied}, Vacant: {vacant}")

    # ---- 4. Occupancy Rate ----
    if total_properties > 0:
        occupancy_rate = (occupied / total_properties) * 100
        print(f"📈 Occupancy Rate: {occupancy_rate:.2f}%")

    # ---- 5. Visualization ----
    try:
        monthly_payments = payments.copy()
        monthly_payments["month"] = pd.to_datetime(monthly_payments["payment_date"]).dt.month
        monthly_data = monthly_payments.groupby("month")["amount_paid"].sum()

        monthly_data.plot(kind="bar", color="skyblue", figsize=(6,4))
        plt.title("Monthly Rent Collection")
        plt.xlabel("Month")
        plt.ylabel("Total Rent (₹)")
        plt.show()
    except Exception as e:
        print("📉 Unable to show chart:", e)


if __name__ == "__main__":
    main()
