# 🛡️ SafeSight – AI-Powered Workplace Safety Monitoring  

## 📌 Overview  
**SafeSight** is an AI-driven safety monitoring system designed to enhance workplace safety in industrial and construction environments.  
It integrates **computer vision models (YOLOv8)** with a **Flask backend** and an **interactive React dashboard** to provide:  
- ✅ **PPE Detection** (helmets, vests, gloves, etc.)  
- 🚭 **Smoke Detection**  
- 🧍 **Posture Monitoring** (unsafe bending/lifting)  
- 🚷 **Restricted Zone Intrusion Alerts**  
- 🔊 **Voice Alerts** with timestamped logs every 15 seconds  

This project secured **2nd place 🥈 in Blaze-A-Trial '25**, recognizing its real-world applicability and innovation.  

---

## 🏗️ Tech Stack  
- **Computer Vision**: [YOLOv8](https://github.com/ultralytics/ultralytics)  
- **Backend**: Python, Flask, OpenCV, NumPy  
- **Frontend**: React.js, Vite, TailwindCSS  
- **Database/Logs**: JSON/CSV storage (extendable to MongoDB/Postgres)  

---

## 🚀 Features  
- 🎥 Real-time **video stream monitoring** via `/video` endpoint  
- 📜 Live **logs API** (`/logs`) for event history  
- 🎙️ Automatic **voice alerts** when violations are detected  
- 📊 **Dashboard panels** for Video Feed + Event Logs side-by-side  
- 🛠️ Modular design for easy extension (fire detection, crowd detection, etc.)  

--- 
