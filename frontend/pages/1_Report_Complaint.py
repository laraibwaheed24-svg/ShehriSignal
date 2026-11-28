import streamlit as st
import requests
from frontend.config import BACKEND_API_URL

st.set_page_config(page_title="Report Complaint", page_icon="📢")

st.title("📢 Report a Civic Issue")
st.write("Tell us about the problem in your area.")

with st.form("complaint_form"):
    title = st.text_input("Complaint Title", placeholder="e.g. Garbage outside school")

    description = st.text_area(
        "Describe the Problem",
        placeholder="Explain what happened and where..."
    )

    location = st.text_input(
        "Location",
        placeholder="Enter area, street, or nearby landmark"
    )

    latitude = st.number_input("Latitude (optional)", value=0.0, format="%.6f")
    longitude = st.number_input("Longitude (optional)", value=0.0, format="%.6f")

    submitted = st.form_submit_button("Submit Complaint")

if submitted:
    if len(title.strip()) < 3 or len(description.strip()) < 10:
        st.error("Please enter a title and description with enough detail.")
    else:
        complaint_data = {
            "title": title,
            "description": description,
            "location": location or None,
            "latitude": latitude if latitude != 0 else None,
            "longitude": longitude if longitude != 0 else None
        }

        try:
            response = requests.post(
                f"{BACKEND_API_URL}/complaints/submit",
                json=complaint_data,
                timeout=60
            )

            if response.status_code == 200:
                result = response.json()
                st.success("Your complaint has been submitted!")
                st.info(f"Your tracking ID: {result['tracking_id']}")
                st.write(f"Suggested category: {result.get('category')}")
                st.write(f"Suggested priority: {result.get('priority')}")
                st.write(f"Suggested department: {result.get('department')}")
            else:
                st.error(f"Submission failed: {response.text}")

        except requests.exceptions.RequestException:
            st.error("Could not connect to the server. Please try again later.")
