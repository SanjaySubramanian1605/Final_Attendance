import streamlit as st
import face_recognition
import cv2
import pickle
import pandas as pd
import os
import csv
import time
from datetime import datetime
from scapy.all import ARP, Ether, srp
import streamlit as st


# === Configuration ===
ENCODING_FILE = "encodings/faces.pkl"
EMPLOYEE_REGISTRY = "employee_registry.csv"
ATTENDANCE_FILE = "attendance_face.csv"
FINAL_RESULT_FILE = "final_attendance_status.csv"
IP_RANGE = "10.1.59.0/24"  # Your Wi-Fi subnet

# === Load known encodings ===
with open(ENCODING_FILE, "rb") as f:
    known_encodings, known_names = pickle.load(f)

# === Load MAC registry ===
employee_mac = {}
if os.path.exists(EMPLOYEE_REGISTRY):
    with open(EMPLOYEE_REGISTRY, "r") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            employee_mac[row[0]] = row[1]

# === Log attendance ===
def log_attendance(name):
    now = datetime.now()
    date, time_now = now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S")

    row = [name, date, time_now, "Entered"]
    with open(ATTENDANCE_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(row)

# === Final Wi-Fi status logger ===
def log_final_status(name, status):
    now = datetime.now()
    row = [name, now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S"), status]

    with open(FINAL_RESULT_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(row)

# === Network scan ===
def scan_for_mac(target_mac):
    arp = ARP(pdst=IP_RANGE)
    ether = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = ether / arp
    result = srp(packet, timeout=3, verbose=0)[0]

    for _, received in result:
        if received.hwsrc.lower() == target_mac.lower():
            return True
    return False

# === Wi-Fi check logic ===
def monitor_wifi(name, mac_address):
    st.info(f"⌛ Waiting 1 minute before starting Wi-Fi scan for {name}...")
    time.sleep(60)

    count = 0
    for i in range(6):
        st.write(f"📡 Checking Wi-Fi presence ({i+1}/6)...")
        if scan_for_mac(mac_address):
            count += 1
            st.success(f"✅ {name} detected on network.")
        else:
            st.warning(f"❌ {name} NOT detected.")
        time.sleep(60)

    final_status = "Present" if count == 6 else "Absent"
    log_final_status(name, final_status)
    st.success(f"📝 Final Attendance for {name}: **{final_status}**")

# === Face Recognition ===
def run_face_recognition():
    st.info("📷 Starting camera...")
    cap = cv2.VideoCapture(0)
    frame_placeholder = st.empty()
    recognized_name = None

    while True:
        ret, frame = cap.read()
        if not ret:
            st.error("Camera not accessible.")
            break

        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small)
        face_encodings = face_recognition.face_encodings(rgb_small, face_locations)

        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(known_encodings, face_encoding)
            face_distances = face_recognition.face_distance(known_encodings, face_encoding)
            best_match_index = face_distances.argmin()

            if matches[best_match_index]:
                recognized_name = known_names[best_match_index]
                st.success(f"🎉 Face recognized: {recognized_name}")
                log_attendance(recognized_name)
                cap.release()
                frame_placeholder.empty()
                return recognized_name

        # Display video in Streamlit
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_placeholder.image(frame_rgb, channels="RGB", caption="Looking for a known face...")

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    frame_placeholder.empty()
    return None

# === UI ===
st.set_page_config(page_title="Face + Wi-Fi Attendance", layout="centered")
st.title("📸 Smart Attendance with Face + Wi-Fi")

if st.button("Start Attendance"):
    name = run_face_recognition()
    if name:
        mac = employee_mac.get(name)
        if mac:
            monitor_wifi(name, mac)
        else:
            st.error(f"⚠️ MAC address not found for {name}.")
    else:
        st.warning("Face not recognized. Try again.")

# === Show Logs ===
st.subheader("📂 Attendance Logs")

col1, col2 = st.columns(2)

with col1:
    st.write("### 🕒 Entry Log")
    if os.path.exists(ATTENDANCE_FILE):
        df1 = pd.read_csv(ATTENDANCE_FILE, names=["Name", "Date", "Time", "Status"])
        st.dataframe(df1)
    else:
        st.info("No entry logs yet.")

with col2:
    st.write("### 📶 Final Wi-Fi Status")
    if os.path.exists(FINAL_RESULT_FILE):
        df2 = pd.read_csv(FINAL_RESULT_FILE, names=["Name", "Date", "Time", "Final Status"])
        st.dataframe(df2)
    else:
        st.info("No final results yet.")
