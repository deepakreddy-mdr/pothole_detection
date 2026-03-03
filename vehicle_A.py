import requests

# This is the pothole location detected by Vehicle A
data = {
    "lat": 17.3850,
    "lon": 78.4867
}

requests.post("http://127.0.0.1:5000/report", json=data)
print("🚨 Vehicle A: Pothole reported")
