"""
Blog Generator URL Configuration

This module defines URL patterns for the blog generator application.

URL Patterns:
    / - Main index page (requires login)
    /login - User login page
    /signup - User registration page
    /logout - User logout action
    /generate-blog - API endpoint to generate blog from YouTube link
    /blog-list - Display list of user's generated blog posts
    /blog-details/<blog_id>/ - Display specific blog post details
"""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('login', views.user_login, name='login'),
    path('signup', views.user_signup, name='signup'),
    path('logout', views.user_logout, name='logout'),
    path('generate-blog', views.generate_blog, name='generate-blog'),
    path('blog-list', views.blog_list, name='blog-list'),
    path('blog-details/<int:blog_id>/', views.blog_details, name='blog-detail'),
]