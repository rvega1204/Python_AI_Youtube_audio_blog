# 🎥 AI YouTube Audio Blog Generator

A Django web application that automatically converts YouTube videos into blog articles using AI. The system downloads the video's audio, generates a transcription, and then creates a structured blog post from it.

## ✨ Features

- 🤖 AI-powered blog generation from YouTube videos
- 📥 YouTube audio download using `pytubefix`
- 🎙️ Transcription with AssemblyAI
- ✍️ Blog content generation with Groq (Llama 3.3 70B Versatile)
- 🔐 User authentication (signup, login, logout)
- 📝 Per-user blog management (list and detail pages)
- ✅ Comprehensive automated tests for models, views, and generation flow

## 📸 Screenshots

### Home Page - Blog Generator
![Home Page](imgs/home.png)

### User Authentication
<p align="center">
  <img src="imgs/login.png" alt="Login Page" width="45%">
  <img src="imgs/signup.png" alt="Signup Page" width="45%">
</p>

### Blog List View
![Blog List](imgs/blogs.png)

## 🛠️ Tech Stack

- **Backend:** Django
- **Database:** PostgreSQL
- **AI Services:** AssemblyAI (transcription), Groq (LLM for blog generation)
- **YouTube:** `pytubefix` for downloading audio streams
- **Testing:** Django TestCase with `unittest.mock`

## 📁 Project Structure

```text
ai_blog_app/
├── ai_blog_app/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── blog_generator/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── signup.html
│   ├── all-blogs.html
│   ├── blog-details.html
│   ├── navbar_component.html
│   └── footer_component.html
├── media/
├── imgs/
├── db.sqlite3
├── manage.py
├── .env.example
└── README.md
```

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- Python 3.8+
- pip (Python package manager)
- Virtual environment tool (venv, virtualenv, or similar)
- **FFmpeg** (required for reliable audio handling)
- AssemblyAI API key
- Groq API key

### Installing FFmpeg

**Windows:**
```bash
choco install ffmpeg
# or download from https://ffmpeg.org/download.html and add it to PATH
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install ffmpeg
```

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/rvega1204/Python_AI_Youtube_audio_blog.git
cd Python_AI_Youtube_audio_blog
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example environment file and edit it:

```bash
cp .env.example .env
```

Edit `.env` and set the following variables:

```text
# Django
DJANGO_SECRET_KEY=your_django_secret_key
DJANGO_DEBUG=True

# AssemblyAI
ASSEMBLYAI_API_KEY=your_assemblyai_api_key

# Groq
GROQ_API_KEY=your_groq_api_key
```

> **Note:** These variables are read in your Django settings and used via `settings.ASSEMBLYAI_API_KEY` and `settings.GROQ_API_KEY` in the views that handle transcription and blog generation.

### 5. Database Setup

Run migrations to create the database schema:

```bash
python manage.py migrate
```

Optionally, create a superuser to access the Django admin interface:

```bash
python manage.py createsuperuser
```

## ▶️ Running the Development Server

```bash
python manage.py runserver
```

The application will be available at:

- **Main page** (requires login): http://127.0.0.1:8000/
- **Login:** http://127.0.0.1:8000/login
- **Signup:** http://127.0.0.1:8000/signup
- **Blog list:** http://127.0.0.1:8000/blog-list
- **Blog detail:** http://127.0.0.1:8000/blog-details/<id>

## ⚙️ How It Works

1. An authenticated user opens the main index page and submits a YouTube URL in the UI.

2. The frontend sends a POST request to `/generate-blog` with a JSON body containing a `link` field.

3. The backend:
   - Retrieves the video title using `pytubefix.YouTube` (function `yt_title`)
   - Downloads the audio-only stream to the `MEDIA_ROOT` folder and converts it to MP3 (function `download_audio`)
   - Sends the audio file to AssemblyAI for transcription and gets the transcript text (function `get_transcription`)
   - Sends the transcription and video title to Groq using the `llama-3.3-70b-versatile` model to generate a detailed blog post (function `generate_blog_from_transcription`)
   - Creates a `BlogPost` object linked to the current user, storing the YouTube title, link, and generated content

4. The endpoint returns the generated content as JSON.

5. The user can view all generated blogs in the blog list page and open each one in the detail view.

## 🔐 Authentication Flow

### Signup (`/signup`)
- Validates username, email format, password length, and password confirmation via `validate_signup_fields`
- Creates a `User` and logs them in on success

### Login (`/login`)
- Validates input fields with `validate_login_credentials`
- Authenticates the user and redirects to the home page on success

### Logout (`/logout`)
- Logs the user out and redirects to the home page

> **Note:** The index view is protected with `login_required` so only authenticated users can access the main generator page.

## 📚 Blog Management

### Model: `BlogPost`

| Field | Description |
|-------|-------------|
| `user` | ForeignKey to Django's User |
| `youtube_title` | Title of the YouTube video |
| `youtube_link` | URL of the YouTube video |
| `generated_content` | AI-generated blog content |
| `created_at` | Auto timestamp when the blog is created |

### List View (`/blog-list`)
Shows only the current user's blog posts, ordered by `created_at` descending.

### Detail View (`/blog-details/<id>`)
Shows the full content of a single blog post. Access is restricted so users can only see their own posts.

## 🧪 Running Tests

The project includes a comprehensive test suite for models, authentication, blog views, and the blog generation workflow.

Run all tests with:

```bash
python manage.py test
```

### Test Coverage

The tests cover:

- **BlogPost model:** creation, string representation, relationships, and deletion behavior
- **Authentication:** login, signup, and logout flows (including error messages and redirects)
- **Views:** index, blog list, and blog detail views, including permission checks and templates
- **Blog generation endpoint** (`/generate-blog`):
  - Handling of invalid methods and JSON payloads
  - Successful generation flow using mocks for YouTube title, transcription, and Groq generation (`yt_title`, `get_transcription`, `generate_blog_from_transcription`)
  - Proper error handling when any step fails

## 🔑 Environment Variables Summary

Required environment variables (in `.env`):

| Variable | Description |
|----------|-------------|
| `DJANGO_SECRET_KEY` | Secret key for Django |
| `DJANGO_DEBUG` | `True` or `False` |
| `ASSEMBLYAI_API_KEY` | API key for AssemblyAI |
| `GROQ_API_KEY` | API key for Groq |

## 📄 License

This project is licensed for educational purposes only.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](https://github.com/rvega1204/Python_AI_Youtube_audio_blog/issues).

## 👤 Author

Copyright (c) 2026 Ricardo Vega

- GitHub: [@rvega1204](https://github.com/rvega1204)

---

⭐ If you found this project helpful, please give it a star!