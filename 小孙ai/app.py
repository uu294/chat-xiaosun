from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
import os
import requests

load_dotenv()
API_URL = os.getenv("API_URL")
API_KEY = os.getenv("API_KEY")
KEY_HEADER = os.getenv("KEY_HEADER", "Authorization")
KEY_PREFIX = os.getenv("KEY_PREFIX", "Bearer")
MODEL = os.getenv("MODEL", "gpt-4o-mini")
SYSTEM_NAME = os.getenv("SYSTEM_NAME", "小孙聊天")
SYSTEM_PROMPT = os.getenv("SYSTEM_PROMPT", "你叫小孙聊天，请用中文友好交流")
BRAND_NAME = os.getenv("BRAND_NAME", "小孙聊天")

app = Flask(__name__, static_folder="static", template_folder="templates")

@app.route("/")
def index():
    return render_template("index.html", system_name=SYSTEM_NAME, system_prompt=SYSTEM_PROMPT, brand_name=BRAND_NAME)

@app.post("/api/chat")
def api_chat():
    payload = request.get_json(force=True) or {}
    messages = payload.get("messages", [])
    if not API_URL or not API_KEY:
        return jsonify({"error": "服务未配置"}), 500
    headers = {
        "Content-Type": "application/json",
        KEY_HEADER: f"{KEY_PREFIX} {API_KEY}" if KEY_PREFIX else API_KEY
    }
    body = {
        "model": MODEL,
        "messages": messages
    }
    try:
        resp = requests.post(API_URL, headers=headers, json=body, timeout=60)
        data = resp.json()
        reply = ""
        if isinstance(data, dict):
            reply = (
                data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
            ) or data.get("reply", "") or data.get("output_text", "")
        return jsonify({"reply": reply, "raw": data})
    except Exception:
        return jsonify({"error": "模型接口错误"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000, debug=False)
