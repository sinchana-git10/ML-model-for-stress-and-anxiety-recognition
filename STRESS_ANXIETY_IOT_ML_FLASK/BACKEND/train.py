# stress_anxiety_training.py

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, confusion_matrix, ConfusionMatrixDisplay
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier

# --------------------------- Load Dataset --------------------------- #
df = pd.read_csv("BACKEND/dataset.csv")

# --------------------------- Exploratory Data Analysis (EDA) --------------------------- #

# Pairplot of features colored by state
sns.pairplot(df, hue="label")
plt.savefig("BACKEND/eda_pairplot.png")
plt.close()

# Correlation heatmap
plt.figure(figsize=(8,6))
sns.heatmap(df.corr(), annot=True, cmap="coolwarm")
plt.title("Feature Correlation Heatmap")
plt.savefig("BACKEND/eda_correlation.png")
plt.close()

# Distribution plots for each feature
for col in ["bloodpressure","oxygen","temperature","heartbeat","sweat","ecg"]:
    plt.figure()
    sns.histplot(df[col], kde=True)
    plt.title(f"{col} distribution")
    plt.savefig(f"BACKEND/eda_{col}_dist.png")
    plt.close()

# --------------------------- Prepare Data --------------------------- #
X = df.drop("label", axis=1)
y = df["label"]

# Encode target labels
from sklearn.preprocessing import LabelEncoder
le = LabelEncoder()
y_encoded = le.fit_transform(y)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded)

# Feature scaling
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# --------------------------- Train & Evaluate Models --------------------------- #
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Random Forest": RandomForestClassifier(n_estimators=100),
    "SVM": SVC(probability=True),
    "Gradient Boosting": GradientBoostingClassifier(),
    "KNN": KNeighborsClassifier(n_neighbors=5)
}

accuracy_dict = {}
best_acc = 0
best_model_name = ""
best_model = None

for name, model in models.items():
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)
    acc = accuracy_score(y_test, y_pred)
    accuracy_dict[name] = acc
    print(f"{name} Accuracy: {acc:.4f}")

    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=le.classes_)
    disp.plot(cmap=plt.cm.Blues)
    plt.title(f"{name} Confusion Matrix")
    plt.savefig(f"BACKEND/cm_{name.replace(' ', '_')}.png")
    plt.close()

    # Update best model
    if acc > best_acc:
        best_acc = acc
        best_model_name = name
        best_model = model

# --------------------------- Compare Accuracies --------------------------- #
plt.figure(figsize=(8,6))
plt.bar(accuracy_dict.keys(), accuracy_dict.values(), color="skyblue")
plt.ylim(0,1)
plt.ylabel("Accuracy")
plt.title("Algorithm Accuracy Comparison")
plt.xticks(rotation=30)
plt.savefig("BACKEND/accuracy_comparison.png")
plt.close()

print(f"Best Model: {best_model_name} with Accuracy: {best_acc:.4f}")

# --------------------------- Save Best Model & Scaler --------------------------- #
with open("BACKEND/best_model.pkl", "wb") as f:
    pickle.dump(best_model, f)

with open("BACKEND/scaler.pkl", "wb") as f:
    pickle.dump(scaler, f)

# --------------------------- Save Label Encoder --------------------------- #
with open("BACKEND/label_encoder.pkl", "wb") as f:
    pickle.dump(le, f)

print("Training complete. Best model, scaler, and label encoder saved.")
