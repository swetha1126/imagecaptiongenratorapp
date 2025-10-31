from flask import Flask, request, jsonify
from flask_cors import CORS
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
import random

app = Flask(__name__)
CORS(app)

# ---- Load BLIP model ----
processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")


# ---- Convert plain description into Insta-style caption ----
def description_to_insta_caption(description: str) -> str:
    d = description.strip().rstrip(".")
    emojis = ["✨", "🌸", "❤️", "💫", "🔥", "💃", "😊", "🌿", "📸", "💎", "🌊", "☀️", "🐶", "🐾"]
    tags = ["#GoodVibes", "#InstaMood", "#OOTD", "#Vibes", "#JustBecause", "#Candid", "#Moments"]

    low = d.lower()
    buckets = []
    if any(k in low for k in ["beach", "sea", "ocean", "shore", "waves"]):
        buckets += ["Ocean state of mind", "Salty air, carefree hair", "Chasing waves, catching vibes"]
    if any(k in low for k in ["mountain", "sky", "sunset", "hike"]):
        buckets += ["Chasing heights & good vibes", "Skies for days", "Peak mood"]
    if any(k in low for k in ["dog", "puppy", "pup"]):
        buckets += ["Living my best paw-sible life", "Dog days done right", "Certified good boy/girl energy"]
    if any(k in low for k in ["cat", "kitten"]):
        buckets += ["Serving purr-fection", "Cat-titude unlocked", "9 lives, endless vibes"]
    if any(k in low for k in ["dress", "outfit", "fashion", "style"]):
        buckets += ["Fit check", "Dressed to impress", "Outfit repeating and thriving"]
    if any(k in low for k in ["food", "dish", "pizza", "cake", "coffee"]):
        buckets += ["Good bites & better vibes", "Fueling the soul", "Taste test: passed"]

    if not buckets:
        buckets = ["Living the moment", "Catch the vibe", "Little things, big smiles",
                   "Just vibes", "Here for the glow", "On my way, in my lane"]

    lead = random.choice(buckets)
    tail_bits = [random.choice(emojis), random.choice(tags)]
    if random.random() < 0.35:
        tail_bits.insert(0, d.capitalize())

    return f"{lead} {' '.join(tail_bits)}"


# ---- Caption endpoint ----
@app.route("/caption", methods=["POST"])
def caption():
    print("📩 Incoming request...")  # Debug log
    print("Request.files ->", request.files)  # Debug log

    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    try:
        image = Image.open(request.files["image"].stream).convert("RGB")
    except Exception as e:
        return jsonify({"error": f"Invalid image: {e}"}), 400

    # Generate description with BLIP
    inputs = processor(image, return_tensors="pt")
    out = model.generate(**inputs, max_length=32)
    description = processor.decode(out[0], skip_special_tokens=True)

    # Make it Instagram style
    insta_caption = description_to_insta_caption(description)

    return jsonify({
        "description": description,
        "insta_caption": insta_caption
    })


if __name__ == "__main__":
    # Run on 0.0.0.0 so Android can access via adb reverse
    app.run(host="0.0.0.0", port=5000, debug=True)
