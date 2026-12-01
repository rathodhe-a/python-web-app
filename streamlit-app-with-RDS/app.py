import streamlit as st
import pymysql
import pandas as pd


def get_connection():
    return pymysql.connect(
        host=st.secrets["rds"]["host"],
        port=st.secrets["rds"]["port"],
        user=st.secrets["rds"]["user"],
        password=st.secrets["rds"]["password"],
        database=st.secrets["rds"]["database"],
        cursorclass=pymysql.cursors.DictCursor
    )


def insert_user(name, email):
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO users (name, email)
                VALUES (%s,%s)
                """,
                (name, email)
            )
        conn.commit()

    finally:
        conn.close()


def get_users():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT *
                FROM users
                ORDER BY id DESC
            """)

            result = cursor.fetchall()

        return result

    finally:
        conn.close()

# Page Settings
st.set_page_config(
    page_title="Cloud Operations Portal",
    page_icon="☁️",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>

.main {
    background-color: #f5f7fa;
}

.stButton>button {
    background-color: #0066ff;
    color: white;
    border-radius: 10px;
    padding: 10px 20px;
}

[data-testid="metric-container"] {
    background: white;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 0 15px rgba(0,0,0,0.1);
}

</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image(
        "https://cdn-icons-png.flaticon.com/512/4144/4144783.png",
        width=100
    )

    st.title("Navigation")

    page = st.radio(
        "Select Menu",
        ["Dashboard", "Users", "Servers", "Reports"]
    )

# Main Header
st.title("☁️ Cloud Operations Portal")

st.markdown(
    """
    Welcome to the Operations Dashboard.

    Monitor infrastructure, users and reports from a single interface.
    """
)

# Dashboard
if page == "Dashboard":

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Servers", "128", "+5")

    with col2:
        st.metric("CPU Usage", "48%", "-2%")

    with col3:
        st.metric("Incidents", "3", "-1")

    st.divider()

    st.subheader("Application Status")

    st.progress(80)

    st.success("All critical services are running")

    st.subheader("Quick Actions")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Start Backup"):
            st.success("Backup Started")

    with col2:
        if st.button("Generate Report"):
            st.success("Report Generated")


# Users
elif page == "Users":

    st.subheader("User Management")

    name = st.text_input("User Name")
    email = st.text_input("Email")

    if st.button("Create User"):

        if name and email:

            insert_user(name, email)

            st.success(
                f"User {name} created successfully"
            )

        else:

            st.warning(
                "Please enter name and email"
            )

    st.divider()

    st.subheader("Existing Users")

    users = get_users()

    if users:
        st.dataframe(
            pd.DataFrame(users),
            use_container_width=True
        )
    else:
        st.info("No users found")


# Servers
elif page == "Servers":

    st.subheader("Server Inventory")

    data = {
        "Server":[
            "Web-01",
            "Web-02",
            "DB-01"
        ],
        "Status":[
            "Running",
            "Running",
            "Running"
        ]
    }

    st.dataframe(data, use_container_width=True)


# Reports
elif page == "Reports":

    st.subheader("Operations Report")

    st.area_chart({
        "CPU":[10,20,80,45,60,35,50]
    })
