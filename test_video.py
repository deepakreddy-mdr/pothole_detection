from ultralytics import YOLO
import cv2

model = YOLO("runs/detect/train/weights/best.pt")

results = model.predict(
    source="test_videos/road.mp4",  # change name if needed
    save=True,
    conf=0.4
)

print(" Video processed. Check runs/detect/predict/")
