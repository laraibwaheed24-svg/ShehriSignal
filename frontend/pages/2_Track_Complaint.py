import streamlit as st
import requests
from frontend.config import BACKEND_API_URL

st.set_page_config(page_title="Track Complaint", page_icon="🔎")

st.title("🔎 Track Your Complaint")
st.write("Enter your tracking ID to check your complaint status.")

tracking_id = st.text_input(
    "Tracking ID",
    placeholder="e.g. SHS-2026-AB12CD34"
)

if st.button("Track Complaint"):
    if not tracking_id.strip():
        st.warning("Please enter your tracking ID.")
    else:
        try:
            response = requests.get(
                f"{BACKEND_API_URL}/complaints/track/{tracking_id.strip()}",
                timeout=30
            )

            if response.status_code == 200:
                complaint = response.json()

                st.success("Complaint found!")

                st.subheader(complaint["title"])
                st.write("**Status:**", complaint["status"])
                st.write("**Category:**", complaint.get("category") or "Not available")
                st.write("**Priority:**", complaint.get("priority") or "Not available")
                st.write("**Department:**", complaint.get("department") or "Not available")
                st.write("**Location:**", complaint.get("location") or "Not provided")
                st.write("**Description:**", complaint["description"])

                st.divider()
                st.subheader("Status History")

                history_response = requests.get(
                    f"{BACKEND_API_URL}/complaints/track/{tracking_id.strip()}/history",
                    timeout=30
                )

                if history_response.status_code == 200:
                    history = history_response.json()

                    if history:
                        for item in history:
                            st.write(
                                f"**{item['new_status']}** — "
                                f"{item.get('created_at', 'Date unavailable')}"
                            )
                    else:
                        st.info("No status updates are available yet.")
                else:
                    st.warning("Complaint found, but status history could not be loaded.")

            elif response.status_code == 404:
                st.error("Complaint not found. Please check your tracking ID.")
            else:
                st.error("Unable to retrieve complaint details.")

        except requests.exceptions.RequestException:
            st.error("Could not connect to the server. Please try again later.")
