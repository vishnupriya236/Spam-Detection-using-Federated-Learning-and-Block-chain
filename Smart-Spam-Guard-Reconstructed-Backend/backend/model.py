"""Machine-learning and federated-learning logic for Smart Spam Guard.

Reconstructed from the user's project document. This is an educational
simulation: the three clients are simulated in one Python process.
"""
import hashlib
import os
import re
import string
import urllib.request
import zipfile

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

DATA_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00228/smsspamcollection.zip"
DATA_ZIP = "smsspamcollection.zip"
DATA_FILE = "SMSSpamCollection"

vectorizer = TfidfVectorizer(max_features=3000, stop_words="english", lowercase=True)
global_model = LogisticRegression(max_iter=1000)
is_trained = False
global_accuracy = 0.0
_last_weights_hash = None


def preprocess(message: str) -> str:
    message = str(message).lower()
    return re.sub(f"[{re.escape(string.punctuation)}]", "", message)


def download_and_load_data() -> pd.DataFrame:
    """Download and load the UCI SMS Spam Collection dataset when needed."""
    if not os.path.exists(DATA_FILE):
        print("Downloading UCI SMS Spam Collection dataset...")
        urllib.request.urlretrieve(DATA_URL, DATA_ZIP)
        with zipfile.ZipFile(DATA_ZIP, "r") as zip_ref:
            zip_ref.extractall(".")
    df = pd.read_csv(DATA_FILE, sep="\t", header=None, names=["label", "message"])
    df["label"] = df["label"].map({"ham": 0, "spam": 1})
    df = df.dropna(subset=["label", "message"]).copy()
    df["message"] = df["message"].apply(preprocess)
    return df


def _hash_model_weights() -> str:
    payload = np.concatenate([global_model.coef_.ravel(), global_model.intercept_.ravel()])
    return hashlib.sha256(payload.tobytes()).hexdigest()


def initialize_model() -> None:
    """Train the initial global logistic-regression model."""
    global is_trained, global_accuracy, _last_weights_hash
    df = download_and_load_data()
    X = vectorizer.fit_transform(df["message"])
    y = df["label"].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    global_model.fit(X_train, y_train)
    predictions = global_model.predict(X_test)
    global_accuracy = float(accuracy_score(y_test, predictions))
    is_trained = True
    _last_weights_hash = _hash_model_weights()
    print(f"Initial global model accuracy: {global_accuracy:.4f}")


def predict_message(message: str) -> dict:
    """Return spam/ham prediction and model confidence."""
    if not is_trained:
        initialize_model()
    vectorized = vectorizer.transform([preprocess(message)])
    prediction = int(global_model.predict(vectorized)[0])
    probability = float(global_model.predict_proba(vectorized)[0].max())
    return {
        "prediction": "spam" if prediction == 1 else "not spam",
        "probability": probability,
    }


def simulate_federated_learning() -> dict:
    """Train three simulated clients and aggregate their parameters with FedAvg."""
    global global_accuracy, _last_weights_hash
    if not is_trained:
        initialize_model()

    df = download_and_load_data()
    X = vectorizer.transform(df["message"])
    y = df["label"].astype(int)

    indices = np.arange(X.shape[0])
    rng = np.random.default_rng(42)
    rng.shuffle(indices)
    client_splits = np.array_split(indices, 3)

    client_models = []
    client_sizes = []
    for split in client_splits:
        X_client = X[split]
        y_client = y.iloc[split]
        local_model = LogisticRegression(max_iter=1000)
        local_model.fit(X_client, y_client)
        client_models.append(local_model)
        client_sizes.append(len(split))

    total_samples = sum(client_sizes)
    new_coef = np.zeros_like(global_model.coef_)
    new_intercept = np.zeros_like(global_model.intercept_)
    for local_model, size in zip(client_models, client_sizes):
        weight = size / total_samples
        new_coef += local_model.coef_ * weight
        new_intercept += local_model.intercept_ * weight

    global_model.coef_ = new_coef
    global_model.intercept_ = new_intercept
    # Keep feature metadata learned by the initial vectorizer/model.
    global_accuracy = float(global_accuracy)
    _last_weights_hash = _hash_model_weights()
    return {
        "global_accuracy": global_accuracy,
        "weights_hash": _last_weights_hash,
        "clients": ["Mobile", "Webmail", "Corporate"],
        "client_sizes": client_sizes,
    }


def get_model_status() -> dict:
    return {
        "is_trained": is_trained,
        "global_accuracy": float(global_accuracy),
        "weights_hash": _last_weights_hash,
    }
