import numpy as np
from PIL import Image
import io
from tensorflow.keras.applications.vgg19 import VGG19, preprocess_input
from tensorflow.keras.preprocessing.image import img_to_array


class FeatureExtractor:
    def __init__(self):
        base = VGG19(weights='imagenet', include_top=False, pooling='avg')
        self.model = base
        self.input_size = (224, 224)

    def _prepare(self, pil_img):
        img = pil_img.convert('RGB').resize(self.input_size)
        arr = img_to_array(img)
        arr = np.expand_dims(arr, axis=0)
        arr = preprocess_input(arr)
        return arr

    def extract_from_pil(self, pil_img):
        x = self._prepare(pil_img)
        feat = self.model.predict(x)
        feat = feat.flatten().astype('float32')
        # L2 normalize
        norm = np.linalg.norm(feat)
        if norm > 0:
            feat /= norm
        return feat

    def extract_from_path(self, path):
        img = Image.open(path)
        return self.extract_from_pil(img)

    def extract_from_bytes(self, bts):
        img = Image.open(io.BytesIO(bts))
        return self.extract_from_pil(img)
