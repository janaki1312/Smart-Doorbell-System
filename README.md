# 🔔 Smart Doorbell System

A Python-based smart doorbell prototype that detects faces, recognizes registered visitors, identifies unknown visitors, captures snapshots, sends email notifications, and maintains a visitor activity dashboard.

## 🚀 Project Overview

This project simulates a smart doorbell system using a laptop webcam instead of a physical Raspberry Pi camera.

It uses computer vision and face recognition to classify visitors as known or unknown. Visitor events are stored locally and displayed through a Streamlit dashboard.

## ✨ Features

- Live webcam-based face detection.
- Face recognition for registered visitors.
- Known and unknown visitor classification.
- Automatic visitor snapshot capture.
- SQLite database for visitor event logging.
- Gmail notifications with unknown visitor snapshots.
- Streamlit dashboard with visitor statistics and history.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenCV | Face detection and recognition |
| LBPH | Lightweight face recognition algorithm |
| Streamlit | Visitor monitoring dashboard |
| SQLite | Visitor event storage |
| Pandas | Dashboard data processing |
| Gmail SMTP | Email notifications |

## 🏗️ System Architecture

1. The laptop webcam captures visitor images.
2. OpenCV detects faces in the video stream.
3. The LBPH recognizer compares detected faces with registered visitors.
4. Visitors are classified as known or unknown.
5. A snapshot and event record are saved.
6. Unknown visitor alerts are sent through Gmail.
7. The Streamlit dashboard displays visitor activity and statistics.

## 📁 Project Structure

```text
Smart-Doorbell-System/
│
├── app.py
├── face_detection.py
├── face_recognition.py
├── train_model.py
├── test_image.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── known_faces/
│   ├── fam/
│   └── janaki/
│
├── visitor_snapshots/       # Local only
├── visitor_logs.db          # Local only
├── face_model.yml           # Generated locally
├── labels.json              # Generated locally
└── .env                     # Private credentials
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Smart-Doorbell-System
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Register visitors

Create a separate folder for each consenting registered visitor inside `known_faces/` and add clear face images.

### 4. Train the recognition model

```bash
python train_model.py
```

This generates:

- `face_model.yml`
- `labels.json`

### 5. Configure email notifications

Create a local `.env` file:

```env
SENDER_EMAIL=your_gmail@gmail.com
GMAIL_APP_PASSWORD=your_app_password
RECEIVER_EMAIL=your_gmail@gmail.com
```

Use a Gmail App Password, not your regular Gmail password. Never commit `.env` to GitHub.

### 6. Start face recognition

```bash
python face_recognition.py
```

### 7. Launch the dashboard

```bash
streamlit run app.py
```

## 📊 Dashboard Features

- Total visitor events.
- Known and unknown visitor counts.
- Visitor distribution chart.
- Recent visitor activity.
- Captured visitor snapshots.
- Complete visitor event history.

## 🔐 Privacy and Security

- Email credentials are stored locally in `.env`.
- Visitor images and event logs are kept locally.
- Only consenting participants should be registered.
- Private visitor photos and biometric data should not be uploaded to a public repository.

## ⚠️ Current Implementation and Limitations

- The project uses a laptop webcam to simulate the Raspberry Pi camera.
- OpenCV Haar Cascade is used for face detection.
- LBPH is used for face recognition; it is not a TinyML neural network.
- The model has been trained using a small sample dataset and has not been validated for real-world security use.
- Recognition can be affected by lighting, face angle and image quality.
- Raspberry Pi deployment and actual TinyML optimization remain future improvements.

## 🔮 Future Improvements

- Deploy on Raspberry Pi with a dedicated camera.
- Explore optimized TinyML-compatible face recognition.
- Improve recognition using a larger, consent-based dataset.
- Add real-time dashboard updates.
- Add visitor search and filtering.
- Improve notification and event management.

## 👩‍💻 Author

**Janaki Nunna**

B.Tech – Computer Science and Engineering

GitHub: [janaki1312](https://github.com/janaki1312)

---

*Developed as part of an IoT internship mini-project.*