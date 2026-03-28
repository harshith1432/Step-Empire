import requests
import json

url = "http://127.0.0.1:8000/signup"
data = {
    "username": "test_user_v5",
    "email": "test_v5@example.com",
    "password": "password123"
}

try:
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.text}")
except Exception as e:
    print(f"Error: {e}")
