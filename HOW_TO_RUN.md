# HOW TO RUN — SENTINEL Surveillance System

## Option A: Docker (Recommended — one command)

**Requirements:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.

```bash
# 1. Open a terminal in the project root:
cd "c:\Users\vinay\OneDrive\Desktop\Surveillance-System"

# 2. Build and start all 4 services:
docker compose up --build
```

Wait ~2-3 minutes for the first build. Then open:

| Service | URL |
|---|---|
| **Dashboard** | http://localhost:5173 |
| **Backend API** | http://localhost:5000/api/health |
| **CV stream** | http://localhost:8000/video_feed |
| **Heatmap** | http://localhost:8000/heatmap |

> **No camera?** Generate a synthetic demo video first:
> ```bash
> pip install opencv-python numpy
> python experiments\generate_demo_video.py
> ```
> Then in the dashboard → **Video Source** panel → upload `datasets/demo.mp4`.

---

## Option B: Local (no Docker — 4 terminals)

### Prerequisites
- Python 3.10+
- Node.js 18+
- MongoDB (Community) running on port 27017

### Terminal 1 — MongoDB (skip if already running)
```bash
# If you have MongoDB locally installed, just start it.
# Or use Docker for just MongoDB:
docker run -d -p 27017:27017 --name mongo mongo:8
```

### Terminal 2 — Backend (Node.js)
```bash
cd "c:\Users\vinay\OneDrive\Desktop\Surveillance-System\backend"
copy .env.example .env        # Windows
npm install
npm run dev
# → Running on http://localhost:5000
```

### Terminal 3 — CV Service (Python)
```bash
cd "c:\Users\vinay\OneDrive\Desktop\Surveillance-System\cv_service"

# Create venv (first time only):
python -m venv .venv
.venv\Scripts\activate        # Windows

pip install -r requirements.txt

# Start (webcam 0):
python main.py

# OR point at a video file:
set VIDEO_SOURCE=..\datasets\demo.mp4
set BACKEND_URL=http://localhost:5000
python main.py

# → Running on http://localhost:8000
```

### Terminal 4 — Frontend (React)
```bash
cd "c:\Users\vinay\OneDrive\Desktop\Surveillance-System\frontend"
copy .env.example .env        # Windows
npm install
npm run dev
# → Running on http://localhost:5173
```

---

## Video Controls (in the dashboard)

| Button | Action |
|---|---|
| **⏸** | Pause — freezes frame, shows all tracked objects + people count + events overlay |
| **▶** | Resume playback |
| **⏮** | Step backward one frame (video files only) |
| **⏭** | Step forward one frame (video files only) |
| **Seek bar** | Drag to jump to any position (video files only) |

> Step and seek only work when a **video file** is loaded, not a live webcam.

---

## Uploading your own video

1. Open http://localhost:5173
2. On the Live Dashboard, find the **Video Source** card
3. Click "Choose .mp4 file…" → select your file
4. Click **Upload & Analyze**

The video is saved to `datasets/uploads/` and immediately becomes the active source.

---

## Checking each service is healthy

```powershell
# Backend
Invoke-WebRequest http://localhost:5000/api/health

# CV service
Invoke-WebRequest http://localhost:8000/health

# CV stream (opens in browser)
Start-Process "http://localhost:8000/video_feed"
```

---

## Stopping

**Docker:**
```bash
docker compose down
```

**Local:** Press `Ctrl+C` in each terminal.
