# 🚀 Protosem_Hackathon  
A prototype system that uses camera-based face detection and simulated Wi-Fi MAC logins during specific time periods to mark attendance automatically.

---

# Face + Wi-Fi Attendance System

## 📌 Project Description

This is an IoT-enabled smart attendance system that combines **face recognition** and **Wi-Fi connectivity verification** to automate attendance marking.

The system recognizes a person’s face using a camera and verifies their presence on the network using MAC address scanning. Attendance is marked only when both conditions are satisfied, ensuring accurate and real-time logging.

This system helps prevent proxy attendance and improves reliability compared to traditional methods.

---

## 🛠️ Features

- 🎯 Face detection and recognition using `face_recognition` library  
- 📶 Wi-Fi connectivity verification using ARP scanning with `scapy`  
- 🗂️ Automatic attendance marking to CSV files  
- 🕒 Detection of Morning (FN) and Afternoon (AN) sessions  
- 🔐 MAC address mapping for user verification  
- 📊 Final attendance summary generation  
- 🧾 Logging system for tracking system activity  
- ⚡ Real-time camera processing  

---

## 🗂️ Modules

- **face_encoding.py** – Encodes known faces and stores them  
- **face_recognition_module.py** – Detects and matches incoming faces  
- **wifi_checker.py** – Scans network and identifies connected MAC addresses  
- **attendance_updater.py** – Updates attendance based on face and MAC presence  
- **mac_addresses.csv** – Maps names to registered MAC addresses  
- **attendance.csv** – Stores daily attendance logs  
- **final_attendance.csv** – Stores final FN/AN attendance summary  

---

## ⚙️ Installation & Requirements

Install required libraries:

```
pip install -r requirements.txt
```

Your `requirements.txt` should contain:

```
face_recognition
opencv-python
scapy
pickle-mixin
numpy
```

> ⚠️ Ensure that `scapy` is properly installed to allow ARP and Ether packet creation and sending.

---

## 🚀 How to Use

1. Add known face images to the `Images/` directory.  
2. Run the encoding script:

```
python encode_faces.py
```

3. Start the main system:

```
python main.py
```

4. Attendance will be logged in:
   - `attendance.csv`
   - `final_attendance.csv`

---

## 🧠 System Workflow

1. Camera captures live video.  
2. Face recognition matches detected faces with stored encodings.  
3. Wi-Fi MAC scanning checks if the registered device is connected.  
4. Attendance is marked only if both face and MAC verification succeed.  
5. FN and AN attendance status is updated automatically.  

---

## 🎯 Use Cases

- Smart classrooms  
- College attendance automation  
- Office employee tracking  
- Secure lab or restricted area monitoring  

---

## 📄 License

This project is licensed for educational and academic use only.

---

## 🤝 Contributing

Pull requests are welcome.  
For major changes, please open an issue first to discuss improvements.

---

## 👨‍💻 Author

Project by **Team True Presence**  
Protosem Hackathon Project
