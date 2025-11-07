from flask import Flask, render_template, request, jsonify
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from pymongo import MongoClient
import numpy as np
import os
import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask import redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "s3cureH3rbalL1nkApp2025!"

# -------------------------------
# Folder to store uploaded images
# -------------------------------
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# -------------------------------
# Load the trained model
# -------------------------------
model = load_model('model1.h5')

# -------------------------------
# Connect to MongoDB
# -------------------------------
client = MongoClient("mongodb://localhost:27017/")
db = client.herballink
collection = db.scans
users_collection = db.users  

# -------------------------------
# Routes for registration/login
# -------------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        fullname = request.form['fullname']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirmPassword']

        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for('register'))

        if users_collection.find_one({"email": email}):
            flash("Email already registered!", "warning")
            return redirect(url_for('register'))

        hashed_pw = generate_password_hash(password)

        users_collection.insert_one({
            "fullname": fullname,
            "email": email,
            "password": hashed_pw,
            "registered_at": datetime.datetime.now()
        })

        flash("Registration successful! You can now login.", "success")
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = users_collection.find_one({"email": email})
        if user and check_password_hash(user['password'], password):
            flash(f"Welcome {user['fullname']}!", "success")
            return redirect(url_for('home'))
        else:
            flash("Invalid email or password!", "danger")
            return redirect(url_for('login'))

    return render_template('login.html')
# -------------------------------
# Fetch Scans from MongoDB
# -------------------------------
@app.route('/scans', methods=['GET'])
def get_scans():
    scans = list(collection.find({}, {"_id": 0}))  # exclude MongoDB's _id
    return jsonify(scans)


# -------------------------------
# Leaf Class Names
# -------------------------------
class_names = ['Aloevera', 'Amruthaballi', 'Arali', 'Bhrami', 'Curry leaves', 'Doddpathre', 'Hibiscus', 'Mint', 'Neem', 'Tulsi', 'Turmeric','Unknown'
]

# -------------------------------
# ✅ Detailed Medicinal Info
# -------------------------------
leaf_info = {
    "Aloevera": {
        "uses": "Soothes burns, reduces scars, hydrates skin, and promotes wound healing.",
        "diseases": ["Eczema", "Psoriasis", "Acne", "Skin ulcers", "Sunburn", "Dry skin"]
    },
    "Amla": {
        "uses": "Rich in Vitamin C, enhances skin glow, and prevents premature aging.",
        "diseases": ["Premature aging", "Skin pigmentation", "Wrinkles"]
    },
    "Amruthaballi": {
        "uses": "Detoxifies blood and reduces skin allergies.",
        "diseases": ["Skin rashes", "Skin allergies"]
    },
    "Tulsi": {
        "uses": "Has antibacterial properties for skin health.",
        "diseases": ["Acne", "Skin infections"]
    },
    "Neem": {
        "uses": "Powerful antimicrobial, treats many skin conditions.",
        "diseases": ["Eczema", "Acne", "Psoriasis", "Ringworm", "Scabies", "Fungal infections"]
    },
    "Mint": {
        "uses": "Cools and refreshes skin.",
        "diseases": ["Acne", "Skin irritation"]
    },
    "Turmeric": {
        "uses": "Natural anti-inflammatory for skin issues.",
        "diseases": ["Eczema", "Psoriasis", "Skin infections", "Wounds", "Acne scars"]
    },
    "Ginger": {
        "uses": "Improves skin elasticity and reduces inflammation.",
        "diseases": ["Inflammatory skin conditions", "Skin aging"]
    },
    "Lemon": {
        "uses": "Lightens pigmentation and reduces acne scars.",
        "diseases": ["Hyperpigmentation", "Acne scars", "Oily skin"]
    },
    "Guava": {
        "uses": "Improves skin texture and prevents premature aging.",
        "diseases": ["Skin aging", "Wrinkles"]
    },
    "Henna": {
        "uses": "Cools skin and treats fungal issues.",
        "diseases": ["Fungal skin infections", "Skin rashes", "Burns"]
    },
    "Hibiscus": {
        "uses": "Rejuvenates skin and reduces aging signs.",
        "diseases": ["Wrinkles", "Skin aging"]
    },
    "Rose": {
        "uses": "Improves skin glow and soothes irritation.",
        "diseases": ["Acne", "Dry skin", "Skin irritation"]
    },
    "Ashoka": {
        "uses": "Has properties for skin rejuvenation.",
        "diseases": ["Skin pigmentation", "Premature aging"]
    },
    "Curry leaves": {
        "uses": "Nourishes skin and prevents dryness.",
        "diseases": ["Dry skin"]
    },
    "Coriender": {
        "uses": "Detoxifies skin and reduces inflammation.",
        "diseases": ["Skin inflammation", "Rashes"]
    },
    "Arali": {
        "uses":"Reduces inflammation, soothes rashes and promotes wound healing.",
        "diseases": ["Eczema","Ringworm","Minor Wounds"]
    },
    "Astma_weed": {
        "uses":"Detoxifies the skin and reduces itching, infections and inflammation.",
        "diseases": ["Warts","Fungal infections","Minor Wounds","Itching"]
    },
    "Badipala": {
        "uses":"Nourishes the skin and helps in reducing rashes, swelling and irritation.",
        "diseases": ["Eczema","Demartitis","Skin Allergies"]
    },
    "Balloon_Vine": {
        "uses":"Soothes the skin and supports healing by reducing pain, redness and inflammation.", 
        "diseases": ["Eczema","Psoriasis","Joint-related skin swellings"]
    },
    "Betel": {
        "uses":"Purifies the skin and helps in reducing acne, itching and bacterial infections.",
        "diseases": ["Acne","Ringworm","Skin ulcers"]
    },
    "Bhrami": {
        "uses":"Rejuvenates the skin and reduces dryness, irritation and inflammation.",
        "diseases": ["Eczema","Psoriasis","Chronic wounds"]
    },
    "Bringaraja": {
        "uses":"Nourishes the skin and helps in reducing inflammation, pigmentaion and minor infections.",
        "diseases": ["Acne","Eczema","Dark spots"]
    },
    "Citron lime (herelikai)": {
        "uses":"Detoxifies the skin while reducing rashes and irritaion.",
        "diseases": ["Skin allergies","Acne","Minor wounds"]
    },
    "Doddpathre": {
        "uses":"Soothes the skin and reduces itching, redness and microbial infections.",
        "diseases": ["Skin rashes","Eczema","Ringworm"]
    }
}

# -------------------------------
# Routes
# -------------------------------
@app.route('/')
def home():
    return render_template('scanning.html')
@app.route('/scan_leaf')
def scan_leaf():
    return render_template('scan_leaf.html')



@app.route('/predict-leaf', methods=['POST'])
def predict_leaf():
    file = request.files['image']  # Get uploaded file
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    # Prepare image for prediction
    img = image.load_img(file_path, target_size=(128, 128))
    img_array = image.img_to_array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)

    # Predict leaf
    prediction = model.predict(img_array)
    predicted_index = np.argmax(prediction)
    confidence = float(np.max(prediction)) * 100

    # ✅ Threshold for "Not a Leaf"
    CONFIDENCE_THRESHOLD = 10.0

    if confidence < CONFIDENCE_THRESHOLD:
        predicted_leaf = "Not a Leaf"
        leaf_data = {"uses": "No medicinal information available.", "diseases": []}
    else:
        predicted_leaf = class_names[predicted_index]
        leaf_data = leaf_info.get(predicted_leaf, {"uses": "No info available", "diseases": []})

    # Save result to MongoDB
    collection.insert_one({
        "leaf_name": predicted_leaf,
        "uses": leaf_data["uses"],
        "diseases": leaf_data["diseases"],
        "confidence": f"{confidence:.2f}%",
        "filename": file.filename,
        "timestamp": datetime.datetime.now()
    })

    return jsonify({
        "leaf_name": predicted_leaf,
        "uses": leaf_data["uses"],
        "diseases": leaf_data["diseases"],
        "confidence": f"{confidence:.2f}%"
    })


@app.route('/leaf-info')
def leaf_info_page():
    return render_template('leaf_info.html')


@app.route('/get-leaf-info')
def get_leaf_info():
    leaf_name = request.args.get('leaf')
    leaf_data = leaf_info.get(leaf_name, {"uses": "No info available", "diseases": []})
    return jsonify(leaf_data)


# -------------------------------
# Run Flask App
# -------------------------------
if __name__ == '__main__':
    app.run(debug=True)
