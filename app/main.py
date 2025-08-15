import os
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, AnyHttpUrl, Field
from typing import Literal, Optional

from app.settings import settings
from app.utils.timecode import parse_timecode, validate_range
from app.services.downloader import get_stream_url, download_best, hash_request
from app.services.clipper import clip_stream_to_file, clip_file_to_file

app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION)

# CORS
if settings.CORS_ALLOW_ALL:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ALLOW_ORIGINS,
        allow_credentials=True,
        allow_methods=settings.CORS_ALLOW_METHODS,
        allow_headers=settings.CORS_ALLOW_HEADERS,
    )

class ClipRequest(BaseModel):
    url: AnyHttpUrl
    start: str | float = Field(..., description="e.g., '90' or '00:01:30'")
    end: str | float = Field(..., description="e.g., '120' or '00:02:00'")
    precise: bool = False
    format: Literal["mp4", "webm"] = "mp4"
    filename: Optional[str] = None
    ret: Literal["file", "path"] = "file"

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.post("/clip")
def clip_endpoint(req: ClipRequest, **headers):
    # Optional API key check
    if settings.REQUIRE_API_KEY:
        provided = headers.get(settings.API_KEY_HEADER.replace("-", "_"))
        if not provided or (settings.API_KEY_VALUE and provided != settings.API_KEY_VALUE):
            raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        start = parse_timecode(req.start)
        end = parse_timecode(req.end)
        validate_range(start, end, max_seconds=settings.MAX_DURATION_SECONDS)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))

    base_name = req.filename if req.filename else f"clip_{hash_request(str(req.url), f'{start:.3f}', f'{end:.3f}', str(req.precise), req.format)}.{req.format}"
    if not base_name.endswith(f".{req.format}"):
        base_name = f"{base_name}.{req.format}"

    out_dir = settings.OUTPUT_DIR
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, base_name)

    # Cache hit
    if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
        return _finalize_response(req.ret, out_path, base_name)

    # Strategy 1: direct progressive stream
    direct = None
    try:
        direct = get_stream_url(str(req.url))
    except Exception as e:
        direct = None

    try:
        if direct:
            direct_url, _ext = direct
            clip_stream_to_file(direct_url, start, end, out_path, req.precise, vext=req.format)
        else:
            # Strategy 2: download locally then clip
            tmp_in = download_best(str(req.url), out_basename=hash_request(str(req.url)))
            clip_file_to_file(tmp_in, start, end, out_path, req.precise, vext=req.format)
            try:
                if os.path.exists(tmp_in):
                    os.remove(tmp_in)
            except:
                pass
    except Exception as e:
        # Cleanup partial output
        try:
            if os.path.exists(out_path) and os.path.getsize(out_path) == 0:
                os.remove(out_path)
        except:
            pass
        raise HTTPException(status_code=502, detail=f"Clipping failed: {str(e)}")

    return _finalize_response(req.ret, out_path, base_name)

def _finalize_response(ret: str, out_path: str, base_name: str):
    if ret == "path":
        return JSONResponse({"path": out_path, "filename": base_name, "size": os.path.getsize(out_path)})
    media_type = "video/mp4" if base_name.endswith(".mp4") else "video/webm"
    return FileResponse(path=out_path, media_type=media_type, filename=base_name)
