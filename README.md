# Logo Processor & Email Delivery

A backend service that accepts a logo/image upload, runs 3 computer vision transformations, and automatically emails the results — all in one step.

---

## What It Does

1. User uploads a logo via the web UI
2. Backend runs 3 CV transformations using OpenCV & NumPy
3. Results are automatically emailed as attachments
4. Download links are shown in the browser

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python + FastAPI |
| CV Processing | OpenCV, NumPy, Pillow |
| Email | Gmail SMTP (smtplib) |
| Frontend | Plain HTML + JavaScript |

---

## Project Structure

```
logo_processor/
├── main.py           # FastAPI app, POST /process endpoint
├── processing.py     # CV transformations (silhouette, border, grayscale)
├── email_sender.py   # Gmail SMTP email logic
├── templates/
│   └── index.html    # Frontend upload page
├── outputs/          # Generated images (auto-created)
├── .env              # Credentials (not committed)
├── .env.example      # Template for env variables
├── requirements.txt
└── README.md
```

---

## Setup Instructions

### 1. Clone / Download the project

```bash
git clone <repo-url>
cd logo_processor
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:

```
SENDER_EMAIL=your_gmail@gmail.com
SENDER_APP_PASSWORD=xxxx xxxx xxxx xxxx
RECIPIENT_EMAIL=recipient@example.com
```

> ⚠️ **Important:** `SENDER_APP_PASSWORD` is a Gmail **App Password**, NOT your regular Gmail password.
> To generate one: Google Account → Security → 2-Step Verification → App Passwords

### 5. Run the server

```bash
uvicorn main:app --reload
```

Open your browser at: **http://localhost:8000**

---

## API

### `POST /process`

Accepts an image upload, runs all 3 transformations, sends email.

**Request:** `multipart/form-data` with field `file`

**Response:**
```json
{
  "silhouette": "generated",
  "border": "generated",
  "grayscale": "generated",
  "email_status": "sent",
  "download_urls": {
    "silhouette": "/outputs/<session_id>/silhouette.png",
    "border": "/outputs/<session_id>/border.png",
    "grayscale": "/outputs/<session_id>/grayscale.png"
  }
}
```

**Error responses:** 400 for invalid input, 500 for processing failure.

---

## CV Processing — Implementation Overview

### Grayscale
- Convert BGR/RGBA image to single-channel grayscale using `cv2.cvtColor`

### Edge / Border
- Convert to grayscale → Gaussian blur (noise reduction) → Canny edge detection → slight dilation
- Result: white edges on black background

### Silhouette
- **For transparent PNG (RGBA):** Extract alpha channel → threshold → find external contours → fill solid
- **For opaque images:** Grayscale → threshold → find external contours → fill solid
- Result: solid black shape on white background

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `SENDER_EMAIL` | Gmail address used to send emails |
| `SENDER_APP_PASSWORD` | 16-character Gmail App Password |
| `RECIPIENT_EMAIL` | Email address to receive the outputs |

---

## Accepted Input

- Formats: PNG, JPG, JPEG
- Max size: 5 MB
- Best results with: transparent PNG logos, icons, symbols
