import os
import uuid
import shutil
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

from processing import process_image
from email_sender import send_processed_images

load_dotenv()

app = FastAPI(title="Logo Processor", version="1.0.0")

os.makedirs("outputs", exist_ok=True)
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@app.get("/", response_class=HTMLResponse)
async def home():
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.post("/process")
async def process(file: UploadFile = File(...)):
    if not file or not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded.")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type '{ext}'. Accepted: PNG, JPG, JPEG.")

    contents = await file.read()
    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File exceeds 5 MB size limit.")

    session_id = uuid.uuid4().hex
    upload_dir = os.path.join("outputs", session_id)
    os.makedirs(upload_dir, exist_ok=True)

    input_path = os.path.join(upload_dir, f"input{ext}")
    with open(input_path, "wb") as f:
        f.write(contents)

    try:
        output_paths = process_image(input_path, upload_dir)
    except Exception as e:
        shutil.rmtree(upload_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=f"Image processing failed: {str(e)}")

    try:
        email_status = send_processed_images(output_paths)
    except Exception as e:
        email_status = f"failed: {str(e)}"

    base_url = f"/outputs/{session_id}"
    return JSONResponse(content={
        "silhouette": "generated",
        "border": "generated",
        "grayscale": "generated",
        "email_status": email_status,
        "download_urls": {
            "silhouette": f"{base_url}/silhouette.png",
            "border": f"{base_url}/border.png",
            "grayscale": f"{base_url}/grayscale.png",
        },
    })


@app.get("/health")
async def health():
    return {"status": "ok"}