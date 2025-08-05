import numpy as np
from keras.models import load_model
import cv2

emotion_model = load_model("emotion_model/_mini_XCEPTION.102-0.66.hdf5", compile = False)
emotion_labels = ['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']

def predict_emotion(gray, face):
    x, y, w, h = face
    roi = gray[y:y+h, x:x+w]
    roi = cv2.resize(roi, (64, 64))
    roi = roi.astype("float") / 255.0
    roi = np.expand_dims(roi, axis=0)
    roi = np.expand_dims(roi, axis=-1)
    preds = emotion_model.predict(roi, verbose=0)[0]
    return emotion_labels[np.argmax(preds)], np.max(preds)
