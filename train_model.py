
import cv2
import os
import json

DATASET_PATH = "known_faces"
MODEL_PATH = "face_model.yml"
LABELS_PATH = "labels.json"

# Load face detector
face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

# Create LBPH recognizer
recognizer = cv2.face.LBPHFaceRecognizer_create()

faces = []
labels = []

label_names = {}
current_label = 0

# Read registered visitor folders
for person_name in os.listdir(DATASET_PATH):

    person_folder = os.path.join(DATASET_PATH, person_name)

    if not os.path.isdir(person_folder):
        continue

    label_names[str(current_label)] = person_name

    for image_name in os.listdir(person_folder):

        image_path = os.path.join(person_folder, image_name)

        image = cv2.imread(image_path)

        if image is None:
            continue

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        detected_faces = face_detector.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(40, 40)
        )

        if len(detected_faces) == 0:
            print("No face found in:", image_path)
            continue

        # Use the largest detected face
        x, y, w, h = max(
            detected_faces,
            key=lambda box: box[2] * box[3]
        )

        face = gray[y:y+h, x:x+w]
        face = cv2.resize(face, (200, 200))

        faces.append(face)
        labels.append(current_label)

    print("Loaded:", person_name)

    current_label += 1

# Check dataset
if len(faces) == 0:
    print("No usable face images found!")
    exit()

if len(set(labels)) < 2:
    print("Add at least two registered people for this demo.")
    exit()

# Train model
recognizer.train(faces, __import__("numpy").array(labels))

# Save trained model
recognizer.save(MODEL_PATH)

# Save person names
with open(LABELS_PATH, "w") as file:
    json.dump(label_names, file, indent=4)

print("\nModel trained successfully!")
print("Total training images:", len(faces))
print("Registered visitors:", label_names)
