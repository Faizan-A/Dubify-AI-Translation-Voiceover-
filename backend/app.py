from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from dubbing import process_video
import subprocess

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route('/outputs/<path:filename>')
def serve_output(filename):
    return send_from_directory(OUTPUT_FOLDER, filename)

@app.route("/upload", methods=["POST"])
def upload_file():
    lang = request.form.get("lang", "hi")
    video_path = None

    # Option 1: Upload file
    if "video" in request.files and request.files["video"].filename != "":
        file = request.files["video"]
        filename = file.filename.strip()
        if filename == "":
            return jsonify({"status": "error", "message": "Invalid filename"}), 400
        video_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(video_path)

    # Option 2: Paste video URL
    elif "video_url" in request.form and request.form["video_url"].strip() != "":
        video_url = request.form.get("video_url").strip()
        video_name = "video_from_url.mp4"
        video_path = os.path.join(UPLOAD_FOLDER, video_name)

        subprocess.run([
            "yt-dlp", "-f", "best", "-o", video_path, video_url
        ])

    else:
        return jsonify({"status": "error", "message": "No video file or URL provided"}), 400

    output_filename = "dubbed_" + os.path.basename(video_path)
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)
    process_video(video_path, output_path, lang)

    return jsonify({
        "status": "success",
        "dubbed_video": f"http://127.0.0.1:5000/outputs/{output_filename}"
    })

if __name__ == "__main__":
    app.run(debug=True)


