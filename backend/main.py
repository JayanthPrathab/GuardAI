import cv2
import numpy as np
import os
import datetime
from ultralytics import YOLO
from flask import Flask, Response, jsonify
import pyttsx3   # 🔊 for voice alerts
import threading

app = Flask(__name__)

# ------------------- SETUP -------------------
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

ppe_model = YOLO("best.pt")
pose_model = YOLO("yolov8n-pose.pt")
zone_model = YOLO("yolov8n.pt")
smoke_model = YOLO("smoke.pt")  

logs = []  # store detections

# 🔊 Init voice engine
engine = pyttsx3.init()
engine.setProperty("rate", 170)

# track last alert times per event
last_alert_time = {}

# ------------------- Helper -------------------
def calculate_angle(a, b, c):
    a, b, c = np.array(a), np.array(b), np.array(c)
    ba = a - b
    bc = c - b
    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    angle = np.degrees(np.arccos(np.clip(cosine_angle, -1.0, 1.0)))
    return angle

def trigger_alert(message):
    """ Speak violation message every 15s max per type """
    global last_alert_time
    now = datetime.datetime.now()
    last_time = last_alert_time.get(message, None)

    if not last_time or (now - last_time).total_seconds() > 15:
        last_alert_time[message] = now
        logs.append({
            "event": message,
            "time": now.strftime("%H:%M:%S")
        })

        # Run TTS in background so it doesn’t block video stream
        threading.Thread(target=lambda: engine.say(message) or engine.runAndWait()).start()

# ------------------- Video Generator -------------------
def gen_frames():
    cap = cv2.VideoCapture(0)
    frame_w, frame_h = int(cap.get(3)), int(cap.get(4))
    zone_x1, zone_y1 = frame_w // 3, frame_h // 3
    zone_x2, zone_y2 = frame_w * 2 // 3, frame_h * 2 // 3

    while True:
        success, frame = cap.read()
        if not success:
            break

        # ---------- PPE Detection ----------
        ppe_results = ppe_model(frame, verbose=False)
        for r in ppe_results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label = r.names[cls_id]
                xyxy = box.xyxy[0].cpu().numpy().astype(int)

                color = (0, 0, 255) if "no" in label.lower() else (0, 255, 0)
                cv2.rectangle(frame, (xyxy[0], xyxy[1]), (xyxy[2], xyxy[3]), color, 2)
                cv2.putText(frame, label, (xyxy[0], xyxy[1] - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

                if "no" in label.lower():
                    trigger_alert(f"PPE violation detected: {label}")

        # ---------- Smoke Detection ----------
        smoke_results = smoke_model(frame, verbose=False)
        for r in smoke_results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label = r.names[cls_id]
                xyxy = box.xyxy[0].cpu().numpy().astype(int)

                cv2.rectangle(frame, (xyxy[0], xyxy[1]), (xyxy[2], xyxy[3]),
                              (128, 0, 128), 2)  # purple for smoke
                cv2.putText(frame, f"SMOKE: {label}", (xyxy[0], xyxy[1] - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (128, 0, 128), 2)

                trigger_alert(f"Smoke detected: {label}")

        # ---------- Posture Detection ----------
        pose_results = pose_model(frame, verbose=False)
        for r in pose_results:
            if r.keypoints is None:
                continue
            for kp in r.keypoints.xy:
                kp = kp.cpu().numpy()
                if len(kp) < 14:
                    continue

                left_shoulder, left_hip, left_knee = kp[5], kp[11], kp[13]
                back_angle = calculate_angle(left_shoulder, left_hip, left_knee)

                if back_angle < 150:
                    text, color = f"Unsafe posture ({int(back_angle)}°)", (0, 0, 255)
                    trigger_alert("Unsafe posture detected")
                else:
                    text, color = f"Safe posture ({int(back_angle)}°)", (0, 255, 0)

                cv2.putText(frame, text, (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)

        # ---------- Zone Detection ----------
        cv2.rectangle(frame, (zone_x1, zone_y1), (zone_x2, zone_y2), (0, 255, 255), 2)
        zone_results = zone_model(frame, verbose=False)
        for r in zone_results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label = r.names[cls_id]
                xyxy = box.xyxy[0].cpu().numpy().astype(int)
                cx, cy = (xyxy[0] + xyxy[2]) // 2, (xyxy[1] + xyxy[3]) // 2

                if zone_x1 < cx < zone_x2 and zone_y1 < cy < zone_y2:
                    cv2.putText(frame, f"ALERT: {label} in zone!", (xyxy[0], xyxy[1] - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                    trigger_alert(f"Restricted zone violation by {label}")

        # encode as JPEG
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


# ------------------- Routes -------------------
@app.route('/video')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/logs')
def get_logs():
    return jsonify(logs[-20:])   # last 20 events


# ------------------- MAIN -------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
