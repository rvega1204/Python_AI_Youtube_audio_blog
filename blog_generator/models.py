"""
Blog Generator Models

This module defines the data models for the AI blog generator application.
"""

from django.db import models
from django.contrib.auth.models import User


class BlogPost(models.Model):
    """
    Model representing a blog post generated from a YouTube video.

    This model stores blog posts that are automatically generated from YouTube video
    transcriptions using AI. Each blog post is associated with a user and contains
    the original YouTube video information along with the generated content.

    Attributes:
        user (ForeignKey): Reference to the User who created the blog post
        youtube_title (CharField): Title of the source YouTube video (max 300 chars)
        youtube_link (URLField): URL of the source YouTube video (max 500 chars, optional)
        generated_content (TextField): AI-generated blog content (optional)
        created_at (DateTimeField): Timestamp when the blog post was created

    Methods:
        __str__(): Returns the YouTube video title as the string representation
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    youtube_title = models.CharField(max_length=300)
    youtube_link = models.URLField(max_length=500, blank=True)
    generated_content = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """
        Return string representation of the blog post.

        Returns:
            str: The YouTube video title
        """
        return self.youtube_title

