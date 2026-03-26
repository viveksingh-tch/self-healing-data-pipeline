from flask import Flask, request, jsonify
from slack_sdk import WebClient
import psycopg2
import os

app = Flask(__name__)

SLACK_TOKEN = "os.environ.get("SLACK_TOKEN", "")"
SLACK_CHANNEL = "os.environ.get("SLACK_CHANNEL", "")"

DB_CONFIG = {
    "host": "host.docker.internal",
    "port": 5432,
    "database": "btrack_db",
    "user": "btrack",
    "password": "btrack123"
}

slack_client = WebClient(token=SLACK_TOKEN)

pending_fixes = {}

@app.route("/slack/events", methods=["POST"])
def slack_events():
    data = request.json

    if data.get("type") == "url_verification":
        return jsonify({"challenge": data["challenge"]})

    if data.get("type") == "event_callback":
        event = data.get("event", {})

        if event.get("type") == "message" and not event.get("bot_id"):
            text = event.get("text", "").strip().lower()
            channel = event.get("channel")
            user = event.get("user")

            if text == "approve" and channel == SLACK_CHANNEL:
                sql_fix = pending_fixes.get("latest")
                if sql_fix:
                    try:
                        conn = psycopg2.connect(**DB_CONFIG)
                        cur = conn.cursor()
                        cur.execute(sql_fix)
                        conn.commit()
                        cur.close()
                        conn.close()

                        slack_client.chat_postMessage(
                            channel=SLACK_CHANNEL,
                            text=f"✅ SQL fix applied successfully by <@{user}>:\n```{sql_fix}```"
                        )
                        pending_fixes.pop("latest", None)
                        print(f"SQL fix applied: {sql_fix}")

                    except Exception as e:
                        slack_client.chat_postMessage(
                            channel=SLACK_CHANNEL,
                            text=f"❌ Failed to apply SQL fix: {str(e)}"
                        )

            elif text == "reject" and channel == SLACK_CHANNEL:
                pending_fixes.pop("latest", None)
                slack_client.chat_postMessage(
                    channel=SLACK_CHANNEL,
                    text=f"❌ SQL fix rejected by <@{user}>. Please investigate manually."
                )

    return jsonify({"status": "ok"})

@app.route("/store_fix", methods=["POST"])
def store_fix():
    data = request.json
    sql_fix = data.get("sql_fix")
    if sql_fix:
        pending_fixes["latest"] = sql_fix
        print(f"Stored pending fix: {sql_fix}")
        return jsonify({"status": "stored"})
    return jsonify({"status": "error", "message": "no sql_fix provided"}), 400

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)