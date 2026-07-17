<<<<<<< HEAD
# Universal Video Downloader

A modern, production-ready web application for downloading videos from YouTube, Instagram, Facebook, and TikTok. Built with **FastAPI** + **React** + **yt-dlp**.

![Universal Video Downloader](https://img.shields.io/badge/version-1.0.0-6366f1?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-0.139-009688?style=flat-square&logo=fastapi&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)

---

## Features

- **Multi-Platform Support** — YouTube (videos & shorts), Instagram (reels, videos, posts), Facebook (reels, videos), TikTok
- **Quality Selection** — Choose resolution from 240p up to 4K, or extract audio as MP3
- **Real-Time Progress** — Live SSE progress bar with speed, ETA, and percentage
- **Modern UI** — Glassmorphism design, dark/light mode, smooth animations, fully responsive
- **No Sign-up Required** — Paste a URL and download instantly
- **FFmpeg Integration** — Automatic audio/video merging and format conversion
- **SEO Optimized** — Meta tags, Open Graph, Twitter Cards, sitemap, robots.txt
- **Accessible** — ARIA labels, keyboard navigation, proper contrast

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite 5, Tailwind CSS 3, Framer Motion |
| Backend | Python 3.10+, FastAPI, Uvicorn |
| Download Engine | yt-dlp, FFmpeg |
| Progress Streaming | Server-Sent Events (SSE) |
| Icons | Lucide React |

---

## Project Structure

```
Video downloader/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py          # API endpoints
│   │   ├── core/
│   │   │   └── config.py          # Settings & environment config
│   │   ├── schemas/
│   │   │   └── video.py           # Pydantic request/response models
│   │   ├── services/
│   │   │   ├── metadata.py        # yt-dlp metadata extraction
│   │   │   └── downloader.py      # Download engine with FFmpeg + SSE
│   │   ├── utils/
│   │   │   └── validators.py      # URL validation per platform
│   │   └── main.py                # FastAPI app factory
│   ├── downloads/                  # Temporary download directory
│   ├── logs/                       # Application logs
│   ├── requirements.txt
│   ├── run.py                      # Server entry point
│   ├── .env
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.jsx          # Navigation with dark mode toggle
│   │   │   ├── Footer.jsx          # Site footer
│   │   │   ├── UrlInput.jsx        # URL input with paste & validation
│   │   │   ├── VideoPreview.jsx    # Video info card with quality selector
│   │   │   ├── QualitySelector.jsx # Quality dropdown
│   │   │   ├── DownloadProgress.jsx# Real-time progress bar
│   │   │   ├── Loader.jsx          # Skeleton loading state
│   │   │   ├── Features.jsx        # Feature cards section
│   │   │   ├── FAQ.jsx             # Accordion FAQ section
│   │   │   └── SupportedPlatforms.jsx # Platform icons
│   │   ├── pages/
│   │   │   └── Home.jsx            # Main homepage
│   │   ├── hooks/
│   │   │   └── useVideoDownload.js # Download state machine hook
│   │   ├── services/
│   │   │   └── api.js              # Axios API client
│   │   ├── App.jsx                 # Root component + dark mode context
│   │   ├── main.jsx                # React entry point
│   │   └── index.css               # Tailwind + custom styles
│   ├── public/
│   │   ├── vite.svg                # Favicon
│   │   ├── robots.txt
│   │   └── sitemap.xml
│   ├── index.html                  # HTML with SEO meta tags
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── package.json
│   ├── .env
│   └── .env.example
│
└── .gitignore
```

---

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** and npm
- **FFmpeg** — must be installed and available on your system PATH
  - Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html) or install via `winget install ffmpeg`
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`

---

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd "Video downloader"
```

### 2. Backend Setup

```bash
cd backend

# Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Copy environment file (edit if needed)
cp .env.example .env
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file (edit if needed)
cp .env.example .env
```

---

## Running the Application

### Start the Backend

```bash
cd backend
python run.py
```

The API server starts at **http://localhost:8000**

### Start the Frontend

```bash
cd frontend
npm run dev
```

The dev server starts at **http://localhost:5173**

Open your browser and navigate to `http://localhost:5173` to use the app.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/video/info` | Extract video metadata (title, thumbnail, qualities) |
| `POST` | `/api/video/download` | Start download with SSE progress stream |
| `GET` | `/api/video/file/{session_id}` | Download the completed file |
| `GET` | `/api/supported-platforms` | List supported platforms |
| `GET` | `/health` | Health check |

### Example: Get Video Info

```bash
curl -X POST http://localhost:8000/api/video/info \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

### Example: Start Download

```bash
curl -X POST http://localhost:8000/api/video/download \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ", "quality": "1080p"}'
```

---

## Environment Variables

### Backend (`.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | `0.0.0.0` | Server bind address |
| `PORT` | `8000` | Server port |
| `FRONTEND_URL` | `http://localhost:5173` | Frontend URL for CORS |
| `DOWNLOAD_FOLDER` | `./downloads` | Temp download directory |
| `MAX_CONCURRENT_DOWNLOADS` | `3` | Max parallel downloads |
| `DOWNLOAD_TIMEOUT` | `300` | Download timeout in seconds |
| `FFMPEG_PATH` | *(empty)* | Custom FFmpeg path (blank = system default) |
| `LOG_LEVEL` | `INFO` | Logging level |

### Frontend (`.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_URL` | `http://localhost:8000/api` | Backend API URL |

---

## Supported Platforms

| Platform | Formats |
|----------|---------|
| **YouTube** | Videos, Shorts, Audio (MP3) |
| **Instagram** | Reels, Videos, Posts with video |
| **Facebook** | Videos, Reels |
| **TikTok** | Videos |

---

## How It Works

1. User pastes a video URL on the homepage
2. Frontend validates the URL format client-side
3. Backend validates against platform-specific regex patterns
4. Backend uses **yt-dlp** to extract metadata (title, thumbnail, duration, uploader, available qualities)
5. Frontend displays a video preview card with quality options
6. User selects quality and clicks download
7. Backend starts downloading via **yt-dlp** with **FFmpeg** for merging
8. Progress is streamed to the frontend via **Server-Sent Events (SSE)**
9. On completion, a session ID is generated and the frontend triggers the file download
10. Temporary files are cleaned up automatically

---

## Building for Production

### Frontend

```bash
cd frontend
npm run build
```

The optimized build is output to `frontend/dist/`. Deploy to Vercel, Netlify, or any static host.

### Backend

Deploy to Render, Railway, Fly.io, or any Python hosting service. Use the `run.py` entry point or:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `FFmpeg not found` | Install FFmpeg and ensure it's on your system PATH, or set `FFMPEG_PATH` in `.env` |
| `ModuleNotFoundError` | Ensure you're in the `backend/` directory with the virtual environment activated |
| CORS errors | Check that `FRONTEND_URL` in backend `.env` matches your frontend URL |
| `yt-dlp extraction error` | Update yt-dlp: `pip install --upgrade yt-dlp` |
| Private/restricted video | Some videos require cookies or are geo-restricted — these cannot be downloaded |
| Frontend proxy not working | Ensure backend is running on port 8000 before starting the frontend |

---

## License

This project is for **personal and educational use only**. Please respect the terms of service of the platforms you download from and comply with applicable copyright laws.

MIT License — see [LICENSE](LICENSE) for details.
=======
# video_downloader
>>>>>>> bbe97e4d47b2187048211b984c871dd4a09ef79f
