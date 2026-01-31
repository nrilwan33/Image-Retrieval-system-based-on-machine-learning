import os
import io
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

from backend.feature_extractor import FeatureExtractor
from backend.faiss_index import FaissIndex
import config

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

fe = FeatureExtractor()
# If index/mapping missing, allow FaissIndex to auto-build from `data/images`
fi = FaissIndex(config.INDEX_PATH, config.MAPPING_PATH, auto_build=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/search', methods=['POST'])
def search():
    if 'image' not in request.files:
        return jsonify({'error': 'no image uploaded'}), 400
    file = request.files['image']
    img_bytes = file.read()
    try:
        vec = fe.extract_from_bytes(img_bytes)
    except Exception as e:
        return jsonify({'error': 'failed to process image', 'detail': str(e)}), 500

    try:
        results = fi.search(vec, k=10)
    except Exception as e:
        return jsonify({'error': 'index not ready', 'detail': str(e)}), 500

    out = []
    for path, score in results:
        rel = os.path.relpath(path, '.')
        out.append({'path': rel.replace('\\', '/'), 'score': float(score)})

    return jsonify({'results': out})


@app.route('/images/<path:filename>')
def images(filename):
    return send_from_directory(os.path.join(os.getcwd(), 'data', 'images'), filename)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
