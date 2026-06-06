import requests
import io

FILES = [
    ('files', ('readme.md', 'Project Readme', 'text/markdown')),
    ('files', ('app.py', 'print("hello")', 'text/x-python'))
]

try:
    # Test Idea
    response = requests.post("http://127.0.0.1:5000/predict-idea", json={"idea": "smart blockchain project", "domain": "AI/ML"})
    print(f"Idea Predict Status: {response.status_code}")
    print(f"Idea Predict Body: {response.text}")

    # Test Folder (multipart/form-data)
    files = [
        ('files', ('readme.md', io.BytesIO(b'# Project Readme\nThis is a cool project'), 'text/markdown')),
        ('files', ('app.py', io.BytesIO(b'import os\nprint("hello")\n'), 'text/x-python'))
    ]
    response = requests.post("http://127.0.0.1:5000/predict-folder", files=files)
    print(f"Folder Predict Status: {response.status_code}")
    print(f"Folder Predict Body: {response.text}")

except Exception as e:
    print(f"Error: {e}")
