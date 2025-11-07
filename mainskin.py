from flask import Flask, request, jsonify, render_template
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import numpy as np
import os

app = Flask(__name__)
model = load_model("skin_disease_model.h5")

# Load class names from classes.txt
with open("classes.txt", "r") as f:
    disease_classes = [line.strip() for line in f]

# Ayurvedic recommendations dictionary
recommendations = {
    "acne": "Neem leaves and turmeric paste can help reduce acne.",
    "ringworm": "Apply crushed basil leaves or turmeric paste to ringworm affected areas.",
    # Add more if needed
}

def predict_disease(img_path):
    try:
        img = image.load_img(img_path, target_size=(128, 128))
        img_array = image.img_to_array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)

        predictions = model.predict(img_array)
        confidence = float(np.max(predictions))
        predicted_index = int(np.argmax(predictions))
        predicted_class = disease_classes[predicted_index]
        return predicted_class, confidence
    except Exception as e:
        return f"Error: {e}", 0.0

@app.route("/")
def index():
    return render_template("scan_skin.html")

@app.route("/predict", methods=["POST"])
def predict():
    if 'image' not in request.files:
        return jsonify({"predicted_class": "No image uploaded", "confidence": "0.0", "recommendation": "N/A"})

    file = request.files['image']
    if file.filename == '':
        return jsonify({"predicted_class": "No selected file", "confidence": "0.0", "recommendation": "N/A"})

    filepath = os.path.join("uploads", file.filename)
    os.makedirs("uploads", exist_ok=True)
    file.save(filepath)

    predicted_class, confidence = predict_disease(filepath)
    recommendation = recommendations.get(predicted_class, "No recommendation found.")

    return jsonify({
        "predicted_class": predicted_class,
        "confidence": f"{confidence:.2f}",
        "recommendation": recommendation
    })

if __name__ == "__main__":
    app.run(debug=True,port=5001)
