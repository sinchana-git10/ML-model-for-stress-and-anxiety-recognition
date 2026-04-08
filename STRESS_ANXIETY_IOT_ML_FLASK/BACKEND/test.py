# stress_anxiety_testing.py

import pickle
import numpy as np

# --------------------------- Load Trained Model --------------------------- #
with open("best_model.pkl", "rb") as f:
    model = pickle.load(f)

with open("scaler.pkl", "rb") as f:
    scaler = pickle.load(f)

with open("label_encoder.pkl", "rb") as f:
    le = pickle.load(f)

# --------------------------- Function to Predict Stress/Anxiety --------------------------- #
def predict_state(blood_pressure, oxygen, temperature, heartbeat, sweat,ecg):
    """
    Inputs:
        blood_pressure : int
        oxygen         : float
        temperature    : float
        heartbeat      : int
        sweat          : int
    Returns:
        predicted state (normal / stress / anxiety)
    """
    # Create numpy array
    input_data = np.array([[blood_pressure, oxygen, temperature, heartbeat, sweat,ecg]])
    
    # Scale the features
    input_scaled = scaler.transform(input_data)
    
    # Predict class
    pred_encoded = model.predict(input_scaled)[0]
    
    # Decode label
    pred_label = le.inverse_transform([pred_encoded])[0]
    
    return pred_label

# --------------------------- Example Usage --------------------------- #
if __name__ == "__main__":
    print("Stress & Anxiety Prediction")
    print("Enter sensor readings below:")

    bp = int(input("Blood Pressure (mmHg): "))
    ox = float(input("Oxygen (SpO2 %): "))
    temp = float(input("Temperature (°C): "))
    hb = int(input("Heartbeat (bpm): "))
    sw = int(input("Sweat (0-4000): "))
    ecg = int(input("ECG (200-800): "))

    state = predict_state(bp, ox, temp, hb, sw,ecg)
    cls_names=["Anxiety","Normal","Stress"]
    print(f"\nPredicted State: {cls_names[state]}")
