
import cv2
import json
import sqlite3
import os
import time
import smtplib

from datetime import datetime
from email.message import EmailMessage
from dotenv import load_dotenv

# -------------------------------
# CONFIGURATION
# -------------------------------

load_dotenv()

MODEL_PATH = "face_model.yml"
LABELS_PATH = "labels.json"
DATABASE_PATH = "visitor_logs.db"
SNAPSHOT_FOLDER = "visitor_snapshots"

LOG_INTERVAL = 10

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL")

os.makedirs(SNAPSHOT_FOLDER, exist_ok=True)

# -------------------------------
# EMAIL NOTIFICATION FUNCTION
# -------------------------------

def send_email_alert(snapshot_path, timestamp):

    if not all([
        SENDER_EMAIL,
        GMAIL_APP_PASSWORD,
        RECEIVER_EMAIL
    ]):
        print("Email credentials missing. Alert not sent.")
        return False

    message = EmailMessage()

    message["Subject"] = "Smart Doorbell: Unknown Visitor Detected!"
    message["From"] = SENDER_EMAIL
    message["To"] = RECEIVER_EMAIL

    message.set_content(
        f"""
An unknown visitor has been detected!

Date and Time: {timestamp}
Status: UNKNOWN VISITOR

The visitor snapshot is attached.

Smart Doorbell Monitoring System
"""
    )

    try:
        with open(snapshot_path, "rb") as image_file:
            image_data = image_file.read()

        message.add_attachment(
            image_data,
            maintype="image",
            subtype="jpeg",
            filename=os.path.basename(snapshot_path)
        )

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(SENDER_EMAIL, GMAIL_APP_PASSWORD)
            server.send_message(message)

        print("Email notification sent successfully!")
        return True

    except Exception as error:
        print("Email notification failed:", error)
        return False


# -------------------------------
# LOAD TRAINED MODEL
# -------------------------------

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(MODEL_PATH)

with open(LABELS_PATH, "r") as file:
    labels = json.load(file)

detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

# -------------------------------
# DATABASE SETUP
# -------------------------------

connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS visitor_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    visitor_name TEXT,
    status TEXT,
    timestamp TEXT,
    snapshot_path TEXT
)
""")

connection.commit()

last_logged = {}

# -------------------------------
# START CAMERA
# -------------------------------

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Could not access webcam!")
    connection.close()
    exit()

print("Smart Doorbell Started!")
print("Visitor logging and email alerts are active.")
print("Press Q to exit.")

# -------------------------------
# MAIN LOOP
# -------------------------------

try:

    while True:

        success, frame = camera.read()

        if not success:
            print("Camera frame unavailable.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = detector.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(40, 40)
        )

        current_time = time.time()

        for (x, y, w, h) in faces:

            face = gray[y:y+h, x:x+w]
            face = cv2.resize(face, (200, 200))

            label, confidence = recognizer.predict(face)

            # -------------------------------
            # CLASSIFY VISITOR
            # -------------------------------

            if confidence < 65 and str(label) in labels:

                visitor_name = labels[str(label)]
                status = "KNOWN"
                display_text = "KNOWN: " + visitor_name
                color = (0, 255, 0)
                visitor_key = visitor_name

            else:

                visitor_name = "Unknown"
                status = "UNKNOWN"
                display_text = "UNKNOWN VISITOR"
                color = (0, 0, 255)
                visitor_key = "UNKNOWN"

            cv2.rectangle(
                frame,
                (x, y),
                (x+w, y+h),
                color,
                2
            )

            cv2.putText(
                frame,
                display_text,
                (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

            # -------------------------------
            # SAVE VISITOR EVENT
            # -------------------------------

            if current_time - last_logged.get(visitor_key, 0) >= LOG_INTERVAL:

                timestamp = datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                filename = datetime.now().strftime(
                    "%Y%m%d_%H%M%S_%f"
                ) + ".jpg"

                snapshot_path = os.path.join(
                    SNAPSHOT_FOLDER,
                    filename
                )

                face_snapshot = frame[y:y+h, x:x+w]

                saved = cv2.imwrite(
                    snapshot_path,
                    face_snapshot
                )

                if saved:

                    cursor.execute("""
                    INSERT INTO visitor_events
                    (visitor_name, status, timestamp, snapshot_path)
                    VALUES (?, ?, ?, ?)
                    """, (
                        visitor_name,
                        status,
                        timestamp,
                        snapshot_path
                    ))

                    connection.commit()

                    last_logged[visitor_key] = current_time

                    print(
                        f"{timestamp} | {status}: "
                        f"{visitor_name} | Snapshot saved"
                    )

                    # Send email only for unknown visitors
                    if status == "UNKNOWN":
                        send_email_alert(
                            snapshot_path,
                            timestamp
                        )

        cv2.imshow(
            "Smart Doorbell - Visitor Recognition",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("\nCamera stopped by user.")

finally:

    camera.release()
    cv2.destroyAllWindows()
    connection.close()

    print("Smart Doorbell stopped.")
