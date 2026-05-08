import numpy as np
from PIL import Image
from tensorflow.keras.models import load_model

model = load_model("app/ml/food_model.h5")

CLASS_NAMES = [
    'Banh beo',
    'Banh bot loc',
    'Banh can',
    'Banh canh',
    'Banh chung',
    'Banh cuon',
    'Banh duc',
    'Banh gio',
    'Banh khot',
    'Banh mi',
    'Banh pia',
    'Banh tet',
    'Banh trang nuong',
    'Banh xeo',
    'Bun bo Hue',
    'Bun dau mam tom',
    'Bun mam',
    'Bun rieu',
    'Bun thit nuong',
    'Ca kho to',
    'Canh chua',
    'Cao lau',
    'Chao long',
    'Com tam',
    'Goi cuon',
    'Hu tieu',
    'Mi quang',
    'Nem chua',
    'Pho',
    'Xoi xeo'
]

def predict_food(image_path: str):

    img = Image.open(image_path).convert("RGB")

    img = img.resize((224, 224))

    img_array = np.array(img) / 255.0

    img_array = np.expand_dims(img_array, axis=0)

    prediction = model.predict(img_array, verbose=0)

    class_index = np.argmax(prediction)

    confidence = float(np.max(prediction))

    food_name = CLASS_NAMES[class_index]

    return {
        "food_name": food_name,
        "confidence": confidence
    }