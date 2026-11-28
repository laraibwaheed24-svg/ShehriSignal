import streamlit as st

st.set_page_config(
    page_title="ShehriSignal",
    page_icon="🏙️",
    layout="wide"
)

st.title("🏙️ ShehriSignal")
st.subheader("Every voice matters. Every issue gets noticed.")

st.write(
    "A platform where citizens can report civic problems, "
    "track complaints, and help improve their communities."
)

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("📢 Report an Issue")
    st.write("Report problems such as garbage, damaged roads, "
             "water shortages, and streetlight failures.")
    if st.button("Submit a Complaint", use_container_width=True):
        st.switch_page("pages/1_Report_Complaint.py")

with col2:
    st.subheader("🔎 Track a Complaint")
    st.write("Check the latest status of a previously submitted complaint.")
    if st.button("Track Complaint", use_container_width=True):
        st.switch_page("pages/2_Track_Complaint.py")
