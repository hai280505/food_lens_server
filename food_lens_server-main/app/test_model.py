import tensorflow as tf
import numpy as np
from PIL import Image

# load model
model = tf.keras.models.load_model("food_model.h5")

# load ảnh test
img = Image.open("test.jpg").convert("RGB")
img = img.resize((224, 224))

img_array = np.array(img) / 255.0
img_array = np.expand_dims(img_array, axis=0)

# predict
pred = model.predict(img_array)

print("Raw prediction:", pred)

# nếu có class name
CLASS_NAMES = ["pho", "banh_mi", "com_tam"]

pred_index = np.argmax(pred)
print("Food:", CLASS_NAMES[pred_index])
print("Confidence:", float(np.max(pred)))