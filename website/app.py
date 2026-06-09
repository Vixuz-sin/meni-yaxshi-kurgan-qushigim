from flask import Flask, render_template, jsonify, send_from_directory
import json
import os
import threading
import sys

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, BASE_DIR)

DATA_FILE = os.path.join(BASE_DIR, 'data', 'birds.json')
IMAGE_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'images')

os.makedirs(IMAGE_FOLDER, exist_ok=True)

app = Flask(__name__)

def load_birds():
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)['birds']

@app.route('/')
def index():
    birds = load_birds()
    return render_template('index.html', birds=birds)

@app.route('/api/birds')
def get_birds():
    return jsonify(load_birds())

@app.route('/static/images/<filename>')
def serve_image(filename):
    return send_from_directory(IMAGE_FOLDER, filename)

def start_bot():
    from bot.bot import main as bot_main
    bot_main()

threading.Thread(target=start_bot, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
