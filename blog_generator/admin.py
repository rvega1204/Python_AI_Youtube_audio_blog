"""
Blog Generator Admin Configuration

This module configures the Django admin interface for the blog generator application.

Registered Models:
    BlogPost - Allows admin users to view and manage generated blog posts
"""

from django.contrib import admin
from .models import BlogPost


# Register the BlogPost model with the admin site
admin.site.register(BlogPost)