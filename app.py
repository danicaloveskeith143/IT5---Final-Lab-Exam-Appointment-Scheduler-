import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(
    page_title="Appointment Scheduler",
    page_icon=":material/calendar_today:",
    layout="wide",
)


# --- HELPER FUNCTIONS ---
def is_time_slot_taken(appointments, chosen_date, chosen_time):
    """Return True if an active appointment already uses the same date and time."""
    for appointment in appointments:
        same_date = appointment["date"] == chosen_date
        same_time = appointment["time"] == chosen_time
        is_active = appointment["status"] == "Active"

        if same_date and same_time and is_active:
            return True

    return False


def count_appointments(appointments):
    """Count active, today's active, and canceled appointments."""
    active_count = 0
    today_count = 0
    canceled_count = 0
    today = date.today()

    for appointment in appointments:
        if appointment["status"] == "Active":
            active_count += 1
            if appointment["date"] == today:
                today_count += 1
        else:
            canceled_count += 1

    return active_count, today_count, canceled_count


def build_schedule_rows(appointments):
    """Format appointments into rows ready for the schedule table."""
    rows = []

    for appointment in appointments:
        row = {
            "Client Name": appointment["client"],
            "Date": appointment["date"].strftime("%B %d, %Y"),
            "Time": appointment["time"].strftime("%I:%M %p"),
            "Purpose": appointment["purpose"],
            "Status": appointment["status"],
        }
        rows.append(row)

    return rows


def get_daily_active_counts(appointments):
    """Count how many active appointments are scheduled on each date."""
    daily_counts = {}

    for appointment in appointments:
        if appointment["status"] == "Active":
            day = appointment["date"]
            if day in daily_counts:
                daily_counts[day] += 1
            else:
                daily_counts[day] = 1

    totals = pd.Series(daily_counts, name="Appointments").sort_index()
    totals.index.name = "Date"
    return totals


# --- SESSION STATE ---
if "appointments" not in st.session_state:
    st.session_state.appointments = []

if "cancel_message" not in st.session_state:
    st.session_state.cancel_message = ""


# --- PAGE HEADER ---
st.title("Appointment Scheduler")
st.write("Manage your appointments easily.")


# --- BOOK AN APPOINTMENT ---
st.header("Book an Appointment")

with st.form("appointment_form"):
    client_name = st.text_input("Client Name")
    appointment_date = st.date_input("Appointment Date", min_value=date.today())
    appointment_time = st.time_input("Appointment Time")
    purpose = st.text_input("Purpose")

    submitted = st.form_submit_button("Book Appointment")

    if submitted:
        clean_name = client_name.strip()
        clean_purpose = purpose.strip()

        if clean_name == "" or clean_purpose == "":
            st.error("Please enter the client name and appointment purpose.")
        elif appointment_date is None or appointment_time is None:
            st.error("Please select a valid appointment date and time.")
        elif is_time_slot_taken(
            st.session_state.appointments, appointment_date, appointment_time
        ):
            st.error("This time slot is already booked. Please choose another time.")
        else:
            new_appointment = {
                "client": clean_name,
                "date": appointment_date,
                "time": appointment_time,
                "purpose": clean_purpose,
                "status": "Active",
            }
            st.session_state.appointments.append(new_appointment)
            st.success("Appointment booked successfully!")


# --- APPOINTMENT SUMMARY ---
appointments = st.session_state.appointments
active_count, today_count, canceled_count = count_appointments(appointments)

st.header("Appointment Summary")

col1, col2, col3 = st.columns(3)
col1.metric("Total Active Appointments", active_count)
col2.metric("Appointments Today", today_count)
col3.metric("Canceled Appointments", canceled_count)


# --- APPOINTMENT SCHEDULE ---
st.header("Appointment Schedule")

if len(appointments) == 0:
    st.info("No appointments yet. Book your first appointment above.")
else:
    schedule_rows = build_schedule_rows(appointments)
    st.dataframe(schedule_rows, width="stretch")

    # Show cancel section below the schedule table
    st.subheader("Cancel an Appointment")

    if st.session_state.cancel_message != "":
        st.success(st.session_state.cancel_message)
        st.session_state.cancel_message = ""

    if active_count == 0:
        st.info("There are no active appointments to cancel.")
    else:
        for index, appointment in enumerate(appointments):
            if appointment["status"] != "Active":
                continue

            formatted_date = appointment["date"].strftime("%b %d, %Y")
            formatted_time = appointment["time"].strftime("%I:%M %p")
            label = f"{appointment['client']} — {formatted_date} at {formatted_time}"

            col1, col2 = st.columns([4, 1])
            col1.write(label)

            if col2.button("Cancel", key=f"cancel_{index}"):
                st.session_state.appointments[index]["status"] = "Canceled"
                st.session_state.cancel_message = "Appointment canceled."
                st.rerun()

    
# --- BAR CHART ---
st.header("Active Appointments by Date")

if active_count == 0:
    st.info("No active appointments to display in the chart.")
else:
    daily_totals = get_daily_active_counts(appointments)
    st.bar_chart(daily_totals)