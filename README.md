# SENTINEL — Behavioral CCTV Surveillance Analytics

A complete classical computer-vision surveillance stack. No YOLO. No TensorFlow. No PyTorch. No face recognition. No pretrained AI models.

Built with:
- **OpenCV + Python** — MOG2 background subtraction, centroid tracking, rule-based behavior detection
- **MongoDB + Express + React + Node** — persistence, REST API, and a futuristic operator dashboard

---

## CV Pipeline

```
Video
  → greyscale
  → Gaussian blur
  → MOG2 background subtraction
  → morphological open/close
  → contour extraction
  → contour filtering (area + aspect ratio)
  → bounding boxes
  → centroid generation
  → Euclidean multi-object tracking
  → trajectory analysis
  → behavioral heuristics
  → suspicion scoring
  → event logging → MongoDB
```

---

## Project Structure

```
surveillance-system/
├── backend/                    Express.js REST API
│   └── src/
│       ├── models/             MongoDB schemas (Event, Zone)
│       ├── routes/             Express routers
│       ├── controllers/        Request handlers
│       └── services/           Analytics, live state, video
├── cv_service/                 Python OpenCV service
│   ├── main.py                 Flask app + frame loop
│   ├── motion_detection.py     MOG2 pipeline
│   ├── contour_detection.py    Contour → Detection dataclass
│   ├── tracker.py              Euclidean centroid tracker
│   ├── trajectory.py           Speed, erratic movement metrics
│   ├── behavior_analysis.py    5 rule-based heuristics
│   ├── zone_detection.py       Ray-casting point-in-polygon
│   ├── heatmap.py              Decaying spatial accumulator
│   ├── visualization.py        Color-coded frame overlays
│   ├── object_counter.py       Live + session people counting
│   └── event_logger.py         HTTP + JSONL fallback delivery
├── frontend/                   React + TailwindCSS + Framer Motion
│   └── src/
│       ├── pages/
│       │   ├── LiveDashboard.jsx    Live feed + overlays
│       │   ├── EventTimeline.jsx    Clickable event log
│       │   ├── AnalyticsDashboard.jsx  Charts + heatmap
│       │   └── ZoneEditorPage.jsx   Draw restricted zones
│       └── components/             Shared UI components
├── datasets/                   Demo videos + uploads
│   └── uploads/                Videos uploaded via UI
├── experiments/
│   └── generate_demo_video.py  Synthetic test video generator
├── docs/
│   ├── architecture.md
│   ├── heuristics.md
│   └── api.md
└── docker-compose.yml
```

---

## Features

| Feature | Status |
|---|---|
| MOG2 background subtraction | ✅ |
| Morphological mask cleaning | ✅ |
| Contour extraction & filtering | ✅ |
| Bounding boxes | ✅ |
| Euclidean centroid tracking | ✅ |
| Persistent object IDs | ✅ |
| Trajectory visualization | ✅ |
| Loitering detection | ✅ |
| Pacing detection | ✅ |
| Running detection | ✅ |
| Erratic movement detection | ✅ |
| Restricted zone intrusion | ✅ |
| Per-object suspicion scoring | ✅ |
| People counting (live + session) | ✅ |
| Movement heatmap | ✅ |
| Event logging → MongoDB | ✅ |
| Live dashboard with canvas overlay | ✅ |
| Event timeline with jump-to-event | ✅ |
| Analytics charts (events + people) | ✅ |
| Zone editor (polygon drawing) | ✅ |
| Video upload + source switching | ✅ |
| Docker Compose deployment | ✅ |
| Fallback JSONL event log | ✅ |

---

## Quick Start — Docker

```bash
cd surveillance-system
docker compose up --build
```

Open:
- **Dashboard**: http://localhost:5173
- **Backend API**: http://localhost:5000/api/health
- **CV stream**: http://localhost:8000/video_feed
- **Heatmap**: http://localhost:8000/heatmap

To generate a synthetic test video (no real camera needed):

```bash
pip install opencv-python numpy
python experiments/generate_demo_video.py
# Output: datasets/demo.mp4
```

Then in the dashboard, use **Upload & Analyze** to load it.

---

## Local Development (without Docker)

### 1. MongoDB

```bash
docker run --name surveillance-mongo -p 27017:27017 -d mongo:8
```

### 2. Backend

```bash
cd backend
cp .env.example .env      # edit MONGODB_URI, CV_SERVICE_URL if needed
npm install
npm run dev               # port 5000
```

### 3. CV Service

```bash
cd cv_service
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

pip install -r requirements.txt

# Point at a video file:
python main.py   # uses VIDEO_SOURCE env var (default: webcam 0)
```

Windows PowerShell:
```powershell
$env:VIDEO_SOURCE = "..\datasets\demo.mp4"
$env:BACKEND_URL  = "http://localhost:5000"
python main.py
```

### 4. Frontend

```bash
cd frontend
cp .env.example .env
npm install
npm run dev               # port 5173
```

---

## How Tracking Works

Each frame, every foreground contour becomes a `Detection` with a centroid and bounding box.  The `CentroidTracker` builds a distance matrix between existing track centroids and incoming detection centroids:

```
d = sqrt((x2 - x1)² + (y2 - y1)²)
```

Pairs are greedily matched from smallest distance upward.  A detection is only matched to a track if `d ≤ max_match_distance` (default 80 px).  Unmatched detections start new tracks.  Tracks not matched for `max_missed_frames` consecutive frames are retired.

Each `Track` maintains:
- `object_id` — unique monotonically increasing integer
- `centroid`, `bbox` — current position
- `trajectory` — ordered list of last N centroids
- `suspicion_score` — decays 1.5 %/frame, capped at 100
- `still_frames` — frames with movement < 4 px
- `direction_changes` — count of turns > 60°
- `missed_frames` — consecutive frames not detected

---

## Behavioral Heuristics

| Behavior | Key Condition | Score |
|---|---|---|
| Loitering | still_frames ≥ 30, dwell_radius ≤ 40 px | +25 |
| Pacing | direction_changes ≥ 4, net_displacement ≤ 90 px | +20 |
| Running | avg_speed ≥ 18 px/frame | +15 |
| Erratic | speed CoV ≥ 0.8 AND direction entropy ≥ 0.65 | +20 |
| Intrusion | centroid inside restricted polygon | +40 |

All behaviors have cooldown periods to prevent event flooding.  See [docs/heuristics.md](docs/heuristics.md) for full details.

---

## Suspicion Scoring

```
each frame:    score = score × 0.985          (slow decay)
event fires:   score = min(100, score + weight)
```

Color coding in the UI:
- 🟢 0–29 — Normal
- 🟡 30–59 — Elevated
- 🔴 60–100 — Critical

---

## API

See [docs/api.md](docs/api.md) for the full REST API reference.

Key endpoints:
- `GET  /api/events` — list behavior events
- `GET  /api/analytics/summary` — aggregated statistics
- `GET  /api/analytics/people-count` — people count trend
- `PUT  /api/zones` — update restricted zones
- `POST /api/videos/upload` — upload MP4
- `GET  /video_feed` — MJPEG stream (CV service)
- `POST /seek` — jump to timestamp in video file
- `GET  /heatmap` — current heatmap PNG

---

## Production Considerations

- Add TLS termination (nginx/Caddy) in front of all services
- Add authentication (JWT or session) to the Express API
- Tune `min_contour_area` for your camera's field of view and height
- Calibrate `avg_speed` threshold for running against actual camera FPS and scene scale
- For multi-camera setups, add a `cameraId` field to events and zones
- Set MongoDB indexes for time-range queries and add a TTL index to auto-expire old events

---

## Documentation

- [Architecture](docs/architecture.md)
- [Heuristics](docs/heuristics.md)
- [REST API](docs/api.md)
