# music_server.py
# MCP-style HTTP server to search Vietnamese music on YouTube

from flask import Flask, request, jsonify, render_template
import requests
import os

app = Flask(__name__)

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"


@app.route("/search_music", methods=["POST"])
def search_music():
    data = request.get_json(silent=True) or {}
    query = data.get("song")
    if not query:
        return jsonify({"error": "Missing 'song' parameter"}), 400

    if not YOUTUBE_API_KEY:
        return jsonify({"error": "YOUTUBE_API_KEY not configured"}), 500

    params = {
        "part": "snippet",
        "q": f"{query} nhạc việt",
        "type": "video",
        "key": YOUTUBE_API_KEY,
        "maxResults": 3
    }

    r = requests.get(YOUTUBE_SEARCH_URL, params=params, timeout=10)
    if r.status_code != 200:
        return jsonify({"error": "YouTube API error", "detail": r.text}), 500

    j = r.json()
    items = j.get("items", [])
    if not items:
        return jsonify({"error": "No results found"}), 404

    results = []
    for it in items:
        vid = it["id"].get("videoId")
        snip = it["snippet"]
        results.append({
            "title": snip.get("title"),
            "channel": snip.get("channelTitle"),
            "url": f"https://www.youtube.com/watch?v={vid}"
        })

    return jsonify({"results": results})


@app.route("/play", methods=["POST"])
def play():
    data = request.get_json(silent=True) or {}
    query = data.get("song")
    if not query:
        return jsonify({"error": "Missing 'song' parameter"}), 400

    resp = search_music()
    if resp.status_code != 200:
        return resp

    body = resp.get_json()
    results = body.get("results", [])
    if not results:
        return jsonify({"error": "No results"}), 404

    top = results[0]

    from urllib.parse import urlparse, parse_qs
    u = top["url"]
    parsed = urlparse(u)
    q = parse_qs(parsed.query)
    video_id = q.get("v", [None])[0]

    player_url = None
    if video_id:
        player_url = f"/player?video_id={video_id}"

    return jsonify({
        "title": top["title"],
        "channel": top["channel"],
        "url": top["url"],
        "player": player_url
    })


@app.route('/player')
def player_page():
    video_id = request.args.get('video_id')
    if not video_id:
        return "Missing video_id", 400
    return render_template('player.html', video_id=video_id)


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
