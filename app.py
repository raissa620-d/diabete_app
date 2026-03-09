import os
import pandas as pd
from flask import Flask, render_template, request
import joblib
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split


app = Flask(__name__)

# --- Chargement du dataset (CSV ou Excel) ---
data_path = "data/diabetes.csv.xls"

ext = os.path.splitext(data_path)[1].lower()
if ext in [".xls", ".xlsx"]:
    try:
        engine = "xlrd" if ext == ".xls" else "openpyxl"
        df = pd.read_excel(data_path, engine=engine)
    except Exception:
        df = pd.read_csv(data_path)
elif ext == ".csv":
    df = pd.read_csv(data_path)
else:
    try:
        df = pd.read_excel(data_path)
    except:
        df = pd.read_csv(data_path)

# --- Préparation & entraînement ---
X = df.drop(columns=["Outcome"])
y = df["Outcome"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
scaler = StandardScaler().fit(X_train)
model  = LogisticRegression(max_iter=1000).fit(
    scaler.transform(X_train), y_train
)
print(f"Modèle entraîné — accuracy test : {model.score(scaler.transform(X_test), y_test):.2%}")

# Sauvegarde et rechargement
joblib.dump(scaler, "scaler.pkl")
joblib.dump(model,  "diabetes_model.pkl")
scaler = joblib.load("scaler.pkl")
model  = joblib.load("diabetes_model.pkl")


# --- Routes Flask ---
@app.route("/", methods=["GET"])
def home():
    # Sur GET, on n’a pas encore de prédiction : on passe None
    return render_template("index.html",
                           result=None,
                           confidence=None)


@app.route("/predict", methods=["POST"])
def predict():
    # Récupération et conversion des champs du formulaire
    data = {
       "Pregnancies":              float(request.form["pregnancies"]),
       "Glucose":                  float(request.form["glucose"]),
       "BloodPressure":            float(request.form["blood_pressure"]),
       "SkinThickness":            float(request.form["skin_thickness"]),
       "Insulin":                  float(request.form["insulin"]),
       "BMI":                      float(request.form["bmi"]),
       "DiabetesPedigreeFunction": float(request.form["dpf"]),
       "Age":                      float(request.form["age"]),
    }
    # Transformation, prédiction et calcul de confiance
    X_new   = pd.DataFrame([data])
    X_scaled= scaler.transform(X_new)
    pred    = model.predict(X_scaled)[0]
    proba   = model.predict_proba(X_scaled)[0, 1]
    result     = "Diabétique" if pred == 1 else "Non diabétique"
    confidence = f"{proba:.1%}"  if pred == 1 else f"{(1-proba):.1%}"

    # On renvoie à index.html avec les variables pour affichage
    return render_template("index.html",
                           result=result,
                           confidence=confidence)

if __name__ == "__main__":
    app.run(debug=True)
