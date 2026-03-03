import requests

# Current location of Vehicle B (near the pothole)
my_location = {
    "lat": 17.3860,
    "lon": 78.4870
}

response = requests.post(
    "http://127.0.0.1:5000/check",
    json=my_location
)

print("🚗 Vehicle B response:")
print(response.json())
