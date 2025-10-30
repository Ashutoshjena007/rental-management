import sqlite3
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

# ---------------------------------------------
# 🔧 Page Setup
# ---------------------------------------------
st.set_page_config(page_title="🏠 Rental Property Dashboard", layout="wide")

# ---------------------------------------------
# 🗂️ Database Connection
# ---------------------------------------------
conn = sqlite3.connect("rental_system.db")
properties = pd.read_sql_query("SELECT * FROM properties", conn)
tenants = pd.read_sql_query("SELECT * FROM tenants", conn)
payments = pd.read_sql_query("SELECT * FROM payments", conn)
conn.close()

# Update property status based on tenant data
occupied_ids = tenants["property_id"].unique().tolist()
properties["status"] = properties["property_id"].apply(
    lambda pid: "occupied" if pid in occupied_ids else "vacant"
)

# ---------------------------------------------
# ✳️ Helper Functions
# ---------------------------------------------
def add_new_tenant():
    with st.form("tenant_form"):
        st.write("### ➕ Add New Tenant")
        vacant_list = properties[properties.status == "vacant"]["property_id"].tolist()
        name = st.text_input("Name")
        contact = st.text_input("Phone")
        property_id = st.selectbox("Select Vacant Property", vacant_list)
        if st.form_submit_button("Submit"):
            conn = sqlite3.connect("rental_system.db")
            conn.execute("INSERT INTO tenants (name, contact, property_id) VALUES (?, ?, ?)",
                         (name, contact, property_id))
            conn.commit()
            conn.close()
            st.success("✅ Tenant Added")
            st.experimental_rerun()

def add_payment():
    with st.form("pay_form"):
        st.write("### 💰 Record Payment")
        tenant_map = tenants.set_index("tenant_id")["name"].to_dict()
        tenant_id = st.selectbox("Select Tenant", tenant_map.keys(), format_func=lambda x: tenant_map[x])
        amount = st.number_input("Amount (₹)", min_value=0.0)
        date = st.date_input("Date")
        if st.form_submit_button("Record"):
            conn = sqlite3.connect("rental_system.db")
            conn.execute("INSERT INTO payments (tenant_id, amount_paid, payment_date) VALUES (?, ?, ?)",
                         (tenant_id, amount, date))
            conn.commit()
            conn.close()
            st.success("✅ Payment Recorded")
            st.experimental_rerun()

# ---------------------------------------------
# 🎨 Styling
# ---------------------------------------------
st.markdown("""
<style>
body { background-color: #0E1117; }

.metric-card {
    background-color: rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 18px;
    text-align: center;
    box-shadow: 0px 3px 12px rgba(0,0,0,0.2);
    transition: all 0.3s ease;
}
.metric-card:hover {
    transform: translateY(-3px);
    box-shadow: 0px 6px 16px rgba(0,0,0,0.4);
}
.metric-value {
    color: #2E8BFF !important;
    font-size: 32px;
    font-weight: bold;
}
.metric-label {
    color: #E0E0E0;
    font-size: 14px;
}

/* Welcome Banner */
.banner {
    background: linear-gradient(90deg, #0047AB, #007BFF);
    color: white;
    text-align: center;
    padding: 18px;
    border-radius: 12px;
    font-size: 18px;
    margin-bottom: 20px;
    font-weight: 500;
}

/* Tab area */
.block-container {
    padding-top: 1rem;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------
# 🏠 Header + Banner
# ---------------------------------------------
st.markdown("<h1 style='text-align:center;'>🏠 Rental Property Dashboard</h1>", unsafe_allow_html=True)
st.markdown(
    "<div class='banner'>Welcome to the <b>Rental Property Management Dashboard</b> — track tenants, payments, and occupancy in real-time.</div>",
    unsafe_allow_html=True
)

# ---------------------------------------------
# 🧭 Tabs
# ---------------------------------------------
tab1, tab2, tab3 = st.tabs(["📊 Overview", "👥 Tenants", "🏡 Properties"])

# ---------- TAB 1: Overview ----------
with tab1:
    c1, c2 = st.columns(2)
    with c1:
        if st.button("➕ Add New Tenant"):
            add_new_tenant()
    with c2:
        if st.button("💰 Record Payment"):
            add_payment()

    # KPI Metrics
    total_properties = len(properties)
    occupied = properties[properties['status'] == 'occupied'].shape[0]
    vacant = properties[properties['status'] == 'vacant'].shape[0]
    total_rent_collected = payments["amount_paid"].sum() if not payments.empty else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.markdown(f"""
    <div class='metric-card'>
        <div class='metric-value'>{total_properties}</div>
        <div class='metric-label'>Total Properties</div>
    </div>
    """, unsafe_allow_html=True)

    col2.markdown(f"""
    <div class='metric-card'>
        <div class='metric-value'>{occupied}</div>
        <div class='metric-label'>Occupied</div>
    </div>
    """, unsafe_allow_html=True)

    col3.markdown(f"""
    <div class='metric-card'>
        <div class='metric-value'>{vacant}</div>
        <div class='metric-label'>Vacant</div>
    </div>
    """, unsafe_allow_html=True)

    col4.markdown(f"""
    <div class='metric-card'>
        <div class='metric-value'>₹{total_rent_collected:,.0f}</div>
        <div class='metric-label'>Total Rent Collected</div>
    </div>
    """, unsafe_allow_html=True)

    # ---- Monthly Rent Chart ----
st.subheader("📊 Monthly Rent Collection")
if not payments.empty:
    payments["month"] = pd.to_datetime(payments["payment_date"]).dt.strftime("%B")
    monthly_data = payments.groupby("month")["amount_paid"].sum().sort_index()

    fig, ax = plt.subplots(figsize=(13, 4)) # ✅ Medium size graph
    monthly_data.plot(kind="bar", ax=ax)
    ax.set_xlabel("Month")
    ax.set_ylabel("Rent Collected (₹)")
    ax.set_title("Monthly Rent Collection")
    st.pyplot(fig)
else:
    st.info("No payment data available.")

  # ---- Occupancy Pie Chart ----
st.subheader("🏡 Occupancy Overview")

pie_data = pd.Series({"Occupied": occupied, "Vacant": vacant})

# Center the chart and make it medium-sized
col_left, col_center, col_right = st.columns([1, 2, 1])
with col_center:
    fig2, ax2 = plt.subplots(figsize=(3, 3)) # ✅ Medium visible size
    wedges, texts, autotexts = ax2.pie(
        pie_data,
        labels=pie_data.index,
        autopct="%1.1f%%",
        startangle=90,
        textprops={'fontsize': 12, 'color': 'white'}
    )

    ax2.set_title("Occupied vs Vacant", fontsize=14, color="white", pad=15)
    ax2.axis("equal")  # Keep the circle proportional
    fig2.patch.set_facecolor("#0E1117")
    ax2.set_facecolor("#0E1117")
    plt.tight_layout()

    st.pyplot(fig2)

# ---------- TAB 2: Tenants ----------
with tab2:
    st.subheader("👥 Tenant Details")
    st.dataframe(tenants)

# ---------- TAB 3: Properties ----------
with tab3:
    st.subheader("🏡 Property Details")
    st.dataframe(properties)
