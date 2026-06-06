import numpy as np
import tensorflow as tf
from PIL import Image
from django.conf import settings

# ─────────────────────────────────────────────
# Chargement unique au démarrage (comme Flutter)
# ─────────────────────────────────────────────
_model = None
_labels = None

def get_model():
    global _model, _labels

    if _model is None:
        print("Chargement du modèle Keras...")
        _model = tf.keras.models.load_model(settings.ML_MODEL_PATH)

        # Récupérer input_size depuis le modèle lui-même
        # Équivalent Flutter : static const int inputSize = 300
        input_shape = _model.input_shape  # ex: (None, 300, 300, 3)
        print(f"✅ Modèle chargé | input_shape: {input_shape}")
        print(f"   Inputs  : {[inp.name for inp in _model.inputs]}")
        print(f"   Outputs : {[out.name for out in _model.outputs]}")

    if _labels is None:
        try:
            with open(settings.ML_LABELS_PATH, 'r') as f:
                _labels = [l.strip() for l in f.readlines() if l.strip()]
            print(f"✅ Labels chargés: {_labels}")
        except FileNotFoundError:
            print("⚠️ Aucun fichier labels trouvé")
            _labels = []

    return _model, _labels


# ─────────────────────────────────────────────
# Prétraitement image — même logique que Flutter
# ─────────────────────────────────────────────
def preprocess_image(image_file, input_size: int):
    """
    Flutter :
      image = img.copyResize(image, width: inputSize, height: inputSize)
      buffer[idx++] = pixel.r / 255.0  ← normalisation [0, 1]
      shape: [1, H, W, C]
    """
    img = Image.open(image_file).convert('RGB')
    img = img.resize((input_size, input_size))          # copyResize équivalent
    img_array = np.array(img, dtype=np.float32) / 255.0 # normalisation [0, 1]
    img_array = np.expand_dims(img_array, axis=0)        # shape [1, H, W, C]
    return img_array


# ─────────────────────────────────────────────
# Softmax — même logique que Flutter
# ─────────────────────────────────────────────
def softmax(logits: np.ndarray) -> np.ndarray:
    """
    Flutter :
      final maxVal = logits.reduce(...)
      expValues[i] = math.exp(logits[i] - maxVal)
      return expValues.map((v) => v / sum)
    """
    max_val = np.max(logits)
    exp_values = np.exp(logits - max_val)   # stabilité numérique
    return exp_values / np.sum(exp_values)


# ─────────────────────────────────────────────
# Prédiction principale
# ─────────────────────────────────────────────
def predict(image_file) -> dict:
    model, labels = get_model()

    # Récupérer input_size dynamiquement depuis le modèle
    input_size = model.input_shape[1]  # ex: 300 pour EfficientNetB3

    # 1. Prétraitement
    img_array = preprocess_image(image_file, input_size)

    # 2. Inférence
    raw_output = model.predict(img_array)   # shape: (1, num_classes)
    scores = raw_output[0]                  # shape: (num_classes,)

    # 3. Softmax si logits bruts — même vérification que Flutter
    total = float(np.sum(scores))
    if abs(total - 1.0) > 0.05:
        print(f"⚠️ Logits détectés (somme={total:.4f}) → softmax appliqué")
        scores = softmax(scores)

    # 4. Construire les prédictions triées — même structure que Flutter
    num_classes = len(scores)
    results = [
        {
            'index': i,
            'label': labels[i] if i < len(labels) else f'Classe {i}',
            'confidence': float(scores[i]),
        }
        for i in range(num_classes)
    ]
    results.sort(key=lambda x: x['confidence'], reverse=True)

    top = results[0] if results else None

    # 5. Sévérité basée sur la confiance du top résultat
    confidence = top['confidence'] if top else 0.0
    if confidence >= 0.85:
        severite = 'critique'
    elif confidence >= 0.65:
        severite = 'elevee'
    elif confidence >= 0.45:
        severite = 'moderee'
    else:
        severite = 'faible'

    return {
        'success': True,
        'predictions': results,          # même structure que Flutter
        'topPrediction': top,            # même clé que Flutter
        'nom_maladie': top['label'] if top else 'Inconnu',
        'confiance': confidence,
        'severite': severite,
    }