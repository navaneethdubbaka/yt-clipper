# YouTube Clipper API

FastAPI service to clip start-end segments from online videos using yt-dlp + FFmpeg.

## Run locally

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000

Ensure ffmpeg is installed (ffmpeg -version).

## Docker

docker build -t yt-clipper .
docker run --rm -p 8000:8000 yt-clipper

## API

GET /healthz -> {"status":"ok"}

POST /clip
Body (JSON):
{
  "url": "https://www.youtube.com/watch?v=XXXX",
  "start": "00:01:00",
  "end": "00:02:30",
  "precise": false,
  "format": "mp4",
  "filename": "intro.mp4",
  "ret": "file"   // "file" | "path"
}

- ret="file": returns binary (download).
- ret="path": returns JSON path and filename on server.

## n8n integration

- Use HTTP Request node:
  - Method: POST
  - URL: http://<host>:8000/clip
  - Headers: Content-Type: application/json
  - Body:
    {
      "url": "https://www.youtube.com/watch?v=XXXX",
      "start": "00:01:00",
      "end": "00:02:30",
      "precise": false,
      "format": "mp4",
      "filename": "clip.mp4",
      "ret": "file"
    }
  - Response: set Response Format = File (to pass binary downstream).

## Notes

- Precise=false: very fast, keyframe-aligned cuts (may be slightly off).
- Precise=true: re-encodes around cuts for accurate timestamps (CPU heavier).
- Outputs saved under app/storage/output; clean up periodically.
- Respect site policies and local laws.
