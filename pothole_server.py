from flask import Flask, render_template, request, url_for
from ultralytics import YOLO
import os
import shutil
import subprocess
from datetime import datetime
from twilio.rest import Client

# WARNING: NEVER hardcode API keys in your source code! Use environment variables instead.
# e.g., os.environ.get("TWILIO_ACCOUNT_SID")
ACCOUNT_SID = "YOUR_TWILIO_ACCOUNT_SID" 
AUTH_TOKEN = "YOUR_TWILIO_AUTH_TOKEN"
TWILIO_NUMBER = "+15706831767"
MY_NUMBER = "+918008486580"   

app = Flask(__name__)

# Load trained YOLO model
model = YOLO("runs/detect/train/weights/best.pt")

UPLOAD_FOLDER = "uploads"
STATIC_FOLDER = "static"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(STATIC_FOLDER, exist_ok=True)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return "No file uploaded"

    file = request.files["file"]
    if file.filename == "":
        return "No file selected"

    filename = file.filename.lower()
    # ADDED .webm SUPPORT HERE
    is_video = filename.endswith((".mp4", ".avi", ".mov", ".webm"))

    # ADDED .webm SUPPORT HERE
    allowed_ext = (".jpg", ".jpeg", ".png", ".bmp", ".mp4", ".avi", ".mov", ".webm")
    if not filename.endswith(allowed_ext):
        return "Unsupported file format"

    upload_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(upload_path)

    # Run YOLO prediction
    results = model.predict(
        source=upload_path,
        save=True,
        conf=0.4
    )

    save_dir = results[0].save_dir

    # Find the largest output file (image or video)
    output_file = None
    max_size = 0

    for f in os.listdir(save_dir):
        full_path = os.path.join(save_dir, f)
        # ADDED .webm SUPPORT HERE so it finds the output
        if os.path.isfile(full_path) and f.lower().endswith((".jpg", ".png", ".mp4", ".avi", ".webm", ".mov")):
            size = os.path.getsize(full_path)
            if size > max_size:
                max_size = size
                output_file = f

    if output_file is None:
        return "Error: YOLO output not found"

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    original_output_path = os.path.join(save_dir, output_file)

    if is_video:
        new_name = f"result_{timestamp}.mp4"
        static_path = os.path.join(STATIC_FOLDER, new_name)
        
        # Convert the YOLO output to a Web-Safe H.264 MP4 using FFmpeg
        try:
            subprocess.run([
                "ffmpeg", "-y", 
                "-i", original_output_path, 
                "-vcodec", "libx264", 
                "-f", "mp4", 
                static_path
            ], check=True)
        except subprocess.CalledProcessError:
            return "Error: Video conversion failed. Make sure FFmpeg is installed on your system."
        except FileNotFoundError:
            return "Error: FFmpeg is not installed or not found in system PATH."
    else:
        new_name = f"result_{timestamp}.jpg"
        static_path = os.path.join(STATIC_FOLDER, new_name)
        shutil.copy(original_output_path, static_path)

    return render_template(
        "index.html",
        output=url_for("static", filename=new_name),
        is_video=is_video,
        time=datetime.now().timestamp()
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)