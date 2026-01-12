# CBIR — VGG19 + FAISS (Flask)

This project is a simple Content-Based Image Retrieval (CBIR) system using VGG19 for features and FAISS for nearest-neighbor search. It uses a local dataset of 10 categories × 50 images each (500 images) downloaded via DuckDuckGo image search.

Quick Start
1. Create a virtualenv and install dependencies:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Download the dataset (will create `data/images/<Category>` folders):

```bash
python download_dataset.py
```

3. Build the FAISS index:

```bash
python build_index.py
```

4. Run the Flask app:

```bash
python app.py
```

5. Open `http://localhost:5000` in your browser.

Notes
- The frontend supports drag & drop, preview, and returns exactly 10 results with similarity scores.
- If you want to reindex after adding images, re-run `python build_index.py`.
# Image-Retrieval-system-based-on-machine-learning