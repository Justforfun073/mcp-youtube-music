# MCP YouTube Music

API server search nhạc Việt trên YouTube, trả về URL và trang player.

## Cài đặt

### Local

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export YOUTUBE_API_KEY="YOUR_KEY"
python music_server.py
```

### Deploy lên Render
- Build command: `pip install -r requirements.txt`
- Start command: `python music_server.py`
- Thêm biến môi trường `YOUTUBE_API_KEY`

## Endpoints
- POST /search_music
- POST /play
- GET /player?video_id=...
