import streamlit as st
import os

st.set_page_config(
    page_title="Admin Dashboard",
    page_icon="🔐",
    layout="wide"
)

st.title("🔐 ShehriSignal Admin Portal")

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

if not st.session_state.admin_logged_in:
    st.subheader("Admin Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if ADMIN_PASSWORD and username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            st.session_state.admin_logged_in = True
            st.rerun()
        else:
            st.error("Invalid username or password.")

else:
    st.success("Welcome to the Admin Dashboard!")
    st.write("Manage and monitor citizen complaints.")

    import requests
    import pandas as pd
    from frontend.config import BACKEND_API_URL

    try:
        response = requests.get(
            f"{BACKEND_API_URL}/admin/complaints",
            auth=(
                os.getenv("ADMIN_USERNAME", "admin"),
                os.getenv("ADMIN_PASSWORD", "")
            ),
            timeout=30
        )

        if response.status_code == 200:
            complaints = response.json()

            if complaints:
                df = pd.DataFrame(complaints)

                total = len(df)
                resolved = len(df[df["status"] == "Resolved"])
                pending = len(df[df["status"] != "Resolved"])

                col1, col2, col3 = st.columns(3)

                col1.metric("Total Complaints", total)
                col2.metric("Resolved", resolved)
                col3.metric("Pending", pending)
                st.divider()
                st.subheader("📊 Complaint Analytics")

                chart_col1, chart_col2 = st.columns(2)

                with chart_col1:
                    st.write("Complaints by Category")

                    category_counts = df["category"].fillna(
                        "Uncategorized"
                    ).value_counts()

                    st.bar_chart(category_counts)

                with chart_col2:
                    st.write("Complaints by Status")

                    status_counts = df["status"].value_counts()

                    st.bar_chart(status_counts)

                st.divider()
                st.subheader("All Complaints")
                st.dataframe(df, use_container_width=True)
                st.divider()
                st.subheader("Update Complaint Status")

                for complaint in complaints:
                    st.write(f"**{complaint['title']}**")
                    st.caption(f"Tracking ID: {complaint['tracking_id']}")

                    col1, col2 = st.columns([3, 1])

                    with col1:
                        new_status = st.selectbox(
                            "Select Status",
                            [
                                "Reported",
                                "Under Review",
                                "In Progress",
                                "Resolved"
                            ],
                            index=[
                                "Reported",
                                "Under Review",
                                "In Progress",
                                "Resolved"
                            ].index(complaint["status"]),
                            key=f"status_{complaint['tracking_id']}"
                         )

                     with col2:
                         if st.button(
                             "Update",
                             key=f"update_{complaint['tracking_id']}"
                         ):
                             try:
                                 update_response = requests.patch(
                                     f"{BACKEND_API_URL}/admin/complaints/{complaint['tracking_id']}/status",
                                     json={"status": new_status},
                                     auth=(
                                         os.getenv("ADMIN_USERNAME", "admin"),
                                         os.getenv("ADMIN_PASSWORD", "")
                                     ),
                                     timeout=30
                                 )

                                 if update_response.status_code == 200:
                                     st.success("Status updated successfully!")
                                     st.rerun()
                                 else:
                                     st.error("Could not update complaint status.")

                            except requests.exceptions.RequestException:
                                st.error("Backend server is unavailable.")

            else:
                st.info("No complaints have been submitted yet.")

        else:
            st.error("Could not load complaints.")

    except requests.exceptions.RequestException:
        st.error("Backend server is unavailable.")
    
    if st.button("Logout"):
        st.session_state.admin_logged_in = False
        st.rerun()
