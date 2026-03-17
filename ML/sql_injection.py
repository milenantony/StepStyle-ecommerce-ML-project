import pandas as pd
import joblib
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras import backend as K

# =========================================================
# 🔥 Load model and vectorizer ONLY ONCE (performance fix)
# =========================================================
vectorizer = joblib.load("ML/vectorizer.joblib")
model = load_model("ML/model_1.h5")

# =========================================================
# 🔥 TensorFlow graph fix (VERY IMPORTANT for Django + TF1)
# =========================================================
try:
    graph = tf.get_default_graph()
except AttributeError:
    graph = tf.compat.v1.get_default_graph()

try:
    session = K.get_session()
except Exception:
    session = None


# =========================================================
# 🧹 Input normalization (REDUCES FALSE POSITIVES)
# =========================================================
def _clean_input(text):
    if text is None:
        return ""
    text = str(text).strip()

    # collapse multiple spaces
    text = " ".join(text.split())

    return text


# =========================================================
# ✅ Main prediction with probability
# =========================================================
def predict_with_prob(inp):
    """
    Returns:
        label: 'sql_injection' or 'no_sql_injection'
        probability: float (0–1)
    """

    inp = _clean_input(inp)

    # very short safe inputs should not be flagged
    if len(inp) <= 2:
        return "no_sql_injection", 0.0

    df = pd.DataFrame({'sen': [inp]})
    x = vectorizer.transform(df['sen'].values.astype('U')).toarray()
    x.shape = (1, 64, 64, 1)

    # 🔒 Thread-safe prediction
    with graph.as_default():
        try:
            if session is not None:
                K.set_session(session)
        except Exception:
            pass
        pred = model.predict(x, verbose=0)

    prob = float(pred[0][1])

    # =====================================================
    # 🔥 TUNED THRESHOLD (CRITICAL FOR FALSE POSITIVES)
    # =====================================================
    label = "sql_injection" if prob >= 0.80 else "no_sql_injection"

    return label, prob


# =========================================================
# 🔁 Backward compatibility (DO NOT REMOVE)
# =========================================================
def predict(inp):
    label, _ = predict_with_prob(inp)
    return label