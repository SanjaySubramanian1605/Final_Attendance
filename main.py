from fastapi import FastAPI, Request, File, UploadFile, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import face_recognition
import pickle
import cv2
import numpy as np
import os
import csv
import time
from datetime import datetime
from scapy.all import ARP, Ether, srp

# === Config ===
ENCODING_FILE = "encodings/faces.pkl"
EMPLOYEE_REGISTRY = "employee_registry.csv"
ATTENDANCE_FILE = "attendance_face.csv"
FINAL_RESULT_FILE = "final_attendance_status.csv"
IP_RANGE = "10.1.59.0/24"

# === Load face encodings ===
with open(ENCODING_FILE, "rb") as f:
    known_encodings, known_names = pickle.load(f)

# === Load MAC addresses ===
employee_mac = {}
if os.path.exists(EMPLOYEE_REGISTRY):
    with open(EMPLOYEE_REGISTRY, "r") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            employee_mac[row[0]] = row[1]

# === App ===
app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# === Utility Functions ===
def log_attendance(name):
    now = datetime.now()
    with open(ATTENDANCE_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([name, now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S"), "Entered"])

def log_final_status(name, status):
    now = datetime.now()
    with open(FINAL_RESULT_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([name, now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S"), status])

def scan_for_mac(target_mac):
    arp = ARP(pdst=IP_RANGE)
    ether = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = ether / arp
    result = srp(packet, timeout=3, verbose=0)[0]

    for _, received in result:
        if received.hwsrc.lower() == target_mac.lower():
            return True
    return False

def monitor_wifi(name, mac_address):
    print(f"[INFO] Waiting 60 seconds before scanning network...")
    time.sleep(60)
    count = 0
    for i in range(6):
        if scan_for_mac(mac_address):
            count += 1
        time.sleep(60)
    status = "Present" if count == 6 else "Absent"
    log_final_status(name, status)
    return status

def recognize_face_from_image(image_np):
    rgb = cv2.cvtColor(image_np, cv2.COLOR_BGR2RGB)
    encodings = face_recognition.face_encodings(rgb)
    if not encodings:
        return None
    face_encoding = encodings[0]
    matches = face_recognition.compare_faces(known_encodings, face_encoding)
    face_distances = face_recognition.face_distance(known_encodings, face_encoding)
    best_match_index = np.argmin(face_distances)
    if matches[best_match_index]:
        return known_names[best_match_index]
    return None

# === Routes ===
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/upload/")
async def upload_image(file: UploadFile = File(...)):
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    name = recognize_face_from_image(image)
    if name:
        log_attendance(name)
        mac = employee_mac.get(name)
        if mac:
            status = monitor_wifi(name, mac)
            return {"message": f"✅ {name} recognized. Wi-Fi status: {status}"}
        else:
            return {"message": f"⚠️ {name} recognized but MAC not found."}
    return {"message": "❌ Face not recognized."}
