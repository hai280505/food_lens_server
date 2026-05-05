import tensorflow as tf
import numpy as np
from PIL import Image
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

# load model
model = tf.keras.models.load_model("app/ml/food_model.h5")

# load ảnh
img = Image.open("test.png").convert("RGB")
img = img.resize((224, 224))

img_array = np.array(img)
print("Shape:", img_array.shape)

img_array = np.expand_dims(img_array, axis=0)
img_array = preprocess_input(img_array)

print("Final shape:", img_array.shape)

# predict
pred = model.predict(img_array)

print("Pred index:", np.argmax(pred))
print("Confidence:", float(np.max(pred)))