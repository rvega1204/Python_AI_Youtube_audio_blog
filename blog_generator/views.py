"""
Blog Generator Views

This module handles the blog generation functionality from YouTube videos.
It processes YouTube links, extracts transcriptions, and generates blog content using AI.
"""

import json
import os
import assemblyai as aai
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from pytubefix import YouTube
from groq import Groq
from .models import BlogPost


# ============================================================================
# VALIDATION FUNCTIONS - Following Single Responsibility Principle
# ============================================================================

def validate_login_credentials(username, password):
    """
    Validate login credentials.
    
    Args:
        username (str): Username provided by user
        password (str): Password provided by user
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if not username or not password:
        return False, "Both username and password are required."
    
    if len(username.strip()) == 0 or len(password.strip()) == 0:
        return False, "Username and password cannot be empty."
    
    return True, None


def validate_email(email):
    """
    Validate email format.
    
    Args:
        email (str): Email address to validate
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if not email or '@' not in email:
        return False, "Invalid email address."
    
    parts = email.split('@')
    if len(parts) != 2 or '.' not in parts[1]:
        return False, "Invalid email address."
    
    return True, None


def validate_signup_fields(username, email, password, repeat_password):
    """
    Validate all signup fields comprehensively.
    
    Args:
        username (str): Username provided by user
        email (str): Email provided by user
        password (str): Password provided by user
        repeat_password (str): Password confirmation
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if not username or not email or not password or not repeat_password:
        return False, "All fields are required."
    
    if (len(username.strip()) == 0 or len(email.strip()) == 0 or 
        len(password.strip()) == 0 or len(repeat_password.strip()) == 0):
        return False, "All fields are required."
    
    is_valid_email, email_error = validate_email(email)
    if not is_valid_email:
        return False, email_error
    
    if password != repeat_password:
        return False, "Passwords do not match."
    
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    
    return True, None


# Create your views here.
@login_required
def index(request):
    """
    Render the main index page.

    Args:
        request: HTTP request object

    Returns:
        Rendered index.html template
    """
    return render(request, 'index.html')

def handle_yt_title(yt_link):
    """
    Fetch the title of a YouTube video.

    Args:
        yt_link (str): YouTube video URL

    Returns:
        tuple: (title, None) on success, (None, JsonResponse) on error
    """
    try:
        return yt_title(yt_link), None
    except Exception as e:
        return None, JsonResponse({'error': f'Failed to fetch YouTube video: {str(e)}'}, status=500)

def handle_transcription(yt_link):
    """
    Extract transcription from a YouTube video.

    Args:
        yt_link (str): YouTube video URL

    Returns:
        tuple: (transcription_text, None) on success, (None, JsonResponse) on error
    """
    try:
        transcription = get_transcription(yt_link)
        if not transcription:
            return None, JsonResponse({'error': 'Transcription failed.'}, status=500)
        return transcription, None
    except Exception as e:
        return None, JsonResponse({'error': f'Transcription error: {str(e)}'}, status=500)

def handle_blog_generation(transcription, title):
    """
    Generate blog content from transcription using AI.

    Args:
        transcription (str): Video transcription text
        title (str): Video title

    Returns:
        tuple: (blog_content, None) on success, (None, JsonResponse) on error
    """
    try:
        blog_content = generate_blog_from_transcription(transcription, title)
        if not blog_content:
            return None, JsonResponse({'error': 'Blog generation failed.'}, status=500)
        return blog_content, None
    except Exception as e:
        return None, JsonResponse({'error': f'Blog generation error: {str(e)}'}, status=500)

def handle_save_blog(user, title, yt_link, blog_content):
    """
    Save the generated blog post to the database.

    Args:
        user (User): The user who created the blog post
        title (str): YouTube video title
        yt_link (str): YouTube video URL
        blog_content (str): Generated blog content

    Returns:
        None on success, JsonResponse on error
    """
    try:
        BlogPost.objects.create(
            user=user,
            youtube_title=title,
            youtube_link=yt_link,
            generated_content=blog_content
        )
        return None
    except Exception as e:
        return JsonResponse({'error': f'Error saving blog post: {str(e)}'}, status=500)

@csrf_exempt
def generate_blog(request):
    """
    Main endpoint to generate a blog post from a YouTube video.

    This view handles the complete blog generation workflow:
    1. Validates the request and extracts the YouTube link
    2. Fetches the video title
    3. Downloads audio and generates transcription
    4. Generates blog content using AI
    5. Saves the blog post to the database

    Args:
        request: HTTP POST request with JSON body containing 'link' field

    Returns:
        JsonResponse with generated blog content or error message

    Request Body:
        {
            "link": "https://youtube.com/watch?v=..."
        }

    Response (Success):
        {
            "content": "Generated blog content..."
        }

    Response (Error):
        {
            "error": "Error description"
        }
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method.'}, status=405)

    try:
        data = json.loads(request.body)
        yt_link = data['link']
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({'error': 'Invalid JSON.'}, status=400)

    title, error = handle_yt_title(yt_link)
    if error:
        return error

    transcription, error = handle_transcription(yt_link)
    if error:
        return error

    blog_content, error = handle_blog_generation(transcription, title)
    if error:
        return error

    error = handle_save_blog(request.user, title, yt_link, blog_content)
    if error:
        return error

    return JsonResponse({'content': blog_content})
    
def yt_title(link):
    """
    Get the title of a YouTube video.

    Args:
        link (str): YouTube video URL

    Returns:
        str: Video title
    """
    yt = YouTube(link)
    return yt.title

def download_audio(link):
    """
    Download audio from a YouTube video and convert to MP3.

    Args:
        link (str): YouTube video URL

    Returns:
        str: Path to the downloaded MP3 file
    """
    yt = YouTube(link)
    audio_stream = yt.streams.filter(only_audio=True).first()
    audio_file_path = audio_stream.download(output_path=settings.MEDIA_ROOT)
    base, _ = os.path.splitext(audio_file_path)
    new_file_path = base + '.mp3'

    # Remove the new file if it already exists
    if os.path.exists(new_file_path):
        os.remove(new_file_path)

    os.rename(audio_file_path, new_file_path)
    return new_file_path

def get_transcription(link):
    """
    Get transcription of a YouTube video using AssemblyAI.

    Args:
        link (str): YouTube video URL

    Returns:
        str: Transcription text
    """
    audio_file = download_audio(link)
    aai.settings.api_key = settings.ASSEMBLYAI_API_KEY
    transcriber = aai.Transcriber()
    transcript = transcriber.transcribe(audio_file)
    return transcript.text

def generate_blog_from_transcription(transcription, title):
    """
    Generate blog content from video transcription using Groq AI.

    Args:
        transcription (str): Video transcription text
        title (str): Video title

    Returns:
        str: Generated blog content
    """
    groq = Groq(api_key=settings.GROQ_API_KEY)
    prompt = f"Generate a detailed blog post based on the following transcription from a YouTube video titled '{title}':\n\n{transcription}\n\nBlog Post:"

    chat_completion = groq.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        model="llama-3.3-70b-versatile",
        max_tokens=1000,
        temperature=0.7,
    )

    return chat_completion.choices[0].message.content

def user_login(request):
    """
    Handle user login with comprehensive validation.

    Args:
        request: HTTP request object (GET or POST)

    Returns:
        Redirect to home on success, or login page with error message
    """
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        
        # Validate credentials format
        is_valid, error_message = validate_login_credentials(username, password)
        if not is_valid:
            return render(request, 'login.html', {'error_message': error_message})
        
        # Authenticate user
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('/')
        else:
            error_message = "Invalid username or password."
            return render(request, 'login.html', {'error_message': error_message})

    return render(request, 'login.html')

def user_signup(request):
    """
    Handle user registration with comprehensive validation.

    Args:
        request: HTTP request object (GET or POST)

    Returns:
        Redirect to home on success, or signup page with error message
    """
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        repeat_password = request.POST.get('repeatPassword', '').strip()

        # Validate all signup fields
        is_valid, error_message = validate_signup_fields(
            username, email, password, repeat_password
        )
        if not is_valid:
            return render(request, 'signup.html', {'error_message': error_message})

        # Create user account
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            user.save()
            login(request, user)
            return redirect('/')
        except Exception as e:
            error_message = f"An error occurred: {str(e)}"
            return render(request, 'signup.html', {'error_message': error_message})

    return render(request, 'signup.html')

def user_logout(request):
    """
    Handle user logout.

    Args:
        request: HTTP request object

    Returns:
        Redirect to home page
    """
    logout(request)
    return redirect('/')

def blog_list(request):
    """
    Display list of all blog posts for the current user.

    Args:
        request: HTTP request object

    Returns:
        Rendered template with list of user's blog posts
    """
    blogs = BlogPost.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'all-blogs.html', {'blog_articles': blogs})

def blog_details(request, blog_id):
    """
    Display details of a specific blog post.

    Args:
        request: HTTP request object
        blog_id (int): ID of the blog post to display

    Returns:
        Rendered template with blog post details, or redirect to blog list if not found
    """
    try:
        blog = BlogPost.objects.get(id=blog_id, user=request.user)
        if request.user != blog.user:
            return redirect('/')
        
        return render(request, 'blog-details.html', {'blog_article_detail': blog})    
    except BlogPost.DoesNotExist:
        return redirect('/blog-list')
