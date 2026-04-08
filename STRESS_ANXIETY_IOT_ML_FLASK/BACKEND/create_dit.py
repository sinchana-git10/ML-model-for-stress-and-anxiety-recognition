import os

# Define the folder structure
folders = [
    "stress_anxiety_app",
    "stress_anxiety_app/models",
    "stress_anxiety_app/static",
    "stress_anxiety_app/static/css",
    "stress_anxiety_app/static/js",
    "stress_anxiety_app/static/images",
    "stress_anxiety_app/templates"
]

# Create directories
for folder in folders:
    os.makedirs(folder, exist_ok=True)

# Create placeholder files
files = {
    "stress_anxiety_app/app.py": "",
    "stress_anxiety_app/database.py": "",
    "stress_anxiety_app/models/best_model.pkl": "",
    "stress_anxiety_app/models/scaler.pkl": "",
    "stress_anxiety_app/models/label_encoder.pkl": "",
    "stress_anxiety_app/static/css/style.css": "",
    "stress_anxiety_app/static/js/script.js": "",
    "stress_anxiety_app/templates/base.html": "",
    "stress_anxiety_app/templates/index.html": "",
    "stress_anxiety_app/templates/login.html": "",
    "stress_anxiety_app/templates/register.html": "",
    "stress_anxiety_app/templates/dashboard.html": "",
    "stress_anxiety_app/templates/predict.html": "",
    "stress_anxiety_app/templates/result.html": "",
    "stress_anxiety_app/templates/history.html": "",
}

# Create files
for file, content in files.items():
    with open(file, "w") as f:
        f.write(content)

print("Directory structure created successfully!")
