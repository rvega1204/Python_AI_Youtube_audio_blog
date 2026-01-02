"""
Blog Generator Tests

This module contains comprehensive tests for the AI blog generator application.
Tests cover models, views, authentication, and blog generation functionality.
"""

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from unittest.mock import patch, MagicMock
import json
from .models import BlogPost


class BlogPostModelTest(TestCase):
    """
    Test cases for the BlogPost model.
    """

    def setUp(self):
        """Set up test data for BlogPost model tests."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.blog_post = BlogPost.objects.create(
            user=self.user,
            youtube_title='Test Video Title',
            youtube_link='https://youtube.com/watch?v=test123',
            generated_content='This is test blog content.'
        )

    def test_blog_post_creation(self):
        """Test that a BlogPost instance is created correctly."""
        self.assertIsInstance(self.blog_post, BlogPost)
        self.assertEqual(self.blog_post.user, self.user)
        self.assertEqual(self.blog_post.youtube_title, 'Test Video Title')
        self.assertEqual(self.blog_post.youtube_link, 'https://youtube.com/watch?v=test123')
        self.assertEqual(self.blog_post.generated_content, 'This is test blog content.')

    def test_blog_post_str_method(self):
        """Test the string representation of BlogPost."""
        self.assertEqual(str(self.blog_post), 'Test Video Title')

    def test_blog_post_user_relationship(self):
        """Test the ForeignKey relationship with User."""
        self.assertEqual(self.blog_post.user.username, 'testuser')
        self.assertIn(self.blog_post, self.user.blogpost_set.all())

    def test_blog_post_created_at_auto(self):
        """Test that created_at is automatically set."""
        self.assertIsNotNone(self.blog_post.created_at)

    def test_blog_post_optional_fields(self):
        """Test that youtube_link and generated_content can be blank."""
        blog_post = BlogPost.objects.create(
            user=self.user,
            youtube_title='Test Title Only'
        )
        self.assertEqual(blog_post.youtube_link, '')
        self.assertEqual(blog_post.generated_content, '')

    def test_blog_post_cascade_delete(self):
        """Test that blog posts are deleted when user is deleted."""
        user_id = self.user.id
        self.user.delete()
        self.assertFalse(BlogPost.objects.filter(user_id=user_id).exists())


class AuthenticationViewsTest(TestCase):
    """
    Test cases for authentication-related views (login, signup, logout).
    """

    def setUp(self):
        """Set up test client and user data."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='existinguser',
            email='existing@example.com',
            password='existingpass123'
        )

    def test_login_page_get(self):
        """Test that login page loads correctly."""
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')

    def test_login_successful(self):
        """Test successful user login."""
        response = self.client.post(reverse('login'), {
            'username': 'existinguser',
            'password': 'existingpass123'
        })
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/')

    def test_login_invalid_credentials(self):
        """Test login with invalid credentials."""
        response = self.client.post(reverse('login'), {
            'username': 'existinguser',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')

    def test_signup_page_get(self):
        """Test that signup page loads correctly."""
        response = self.client.get(reverse('signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'signup.html')

    def test_signup_successful(self):
        """Test successful user registration."""
        response = self.client.post(reverse('signup'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'newpass123',
            'repeatPassword': 'newpass123'
        })
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/')
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_signup_password_mismatch(self):
        """Test signup with mismatched passwords."""
        response = self.client.post(reverse('signup'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'password123',
            'repeatPassword': 'different123'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Passwords do not match')
        self.assertFalse(User.objects.filter(username='newuser').exists())

    def test_signup_duplicate_username(self):
        """Test signup with existing username."""
        response = self.client.post(reverse('signup'), {
            'username': 'existinguser',
            'email': 'another@example.com',
            'password': 'password123',
            'repeatPassword': 'password123'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'An error occurred')

    def test_logout(self):
        """Test user logout."""
        self.client.login(username='existinguser', password='existingpass123')
        response = self.client.get(reverse('logout'), follow=True)
        self.assertEqual(response.status_code, 200)


class BlogViewsTest(TestCase):
    """
    Test cases for blog-related views (index, list, details).
    """

    def setUp(self):
        """Set up test client, user, and blog posts."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='otherpass123'
        )
        self.blog_post = BlogPost.objects.create(
            user=self.user,
            youtube_title='Test Blog Post',
            youtube_link='https://youtube.com/watch?v=test',
            generated_content='Test content for the blog.'
        )

    def test_index_requires_login(self):
        """Test that index page requires authentication."""
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.url)

    def test_index_authenticated_user(self):
        """Test that authenticated users can access index page."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')

    def test_blog_list_view(self):
        """Test blog list displays user's blog posts."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('blog-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'all-blogs.html')
        self.assertContains(response, 'Test Blog Post')

    def test_blog_list_only_shows_user_blogs(self):
        """Test that blog list only shows current user's posts."""
        other_blog = BlogPost.objects.create(
            user=self.other_user,
            youtube_title='Other User Blog',
            youtube_link='https://youtube.com/watch?v=other'
        )
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('blog-list'))
        self.assertContains(response, 'Test Blog Post')
        self.assertNotContains(response, 'Other User Blog')

    def test_blog_details_view(self):
        """Test blog details page displays correctly."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('blog-detail', args=[self.blog_post.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog-details.html')
        self.assertContains(response, 'Test Blog Post')
        self.assertContains(response, 'Test content for the blog.')

    def test_blog_details_unauthorized_access(self):
        """Test that users cannot access other users' blog posts."""
        self.client.login(username='otheruser', password='otherpass123')
        response = self.client.get(reverse('blog-detail', args=[self.blog_post.id]))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/blog-list')

    def test_blog_details_nonexistent_blog(self):
        """Test accessing non-existent blog redirects to blog list."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('blog-detail', args=[9999]))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/blog-list')


class BlogGenerationTest(TestCase):
    """
    Test cases for blog generation functionality.
    """

    def setUp(self):
        """Set up test client and user."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')

    def test_generate_blog_invalid_method(self):
        """Test that generate_blog only accepts POST requests."""
        response = self.client.get(reverse('generate-blog'))
        self.assertEqual(response.status_code, 405)
        data = json.loads(response.content)
        self.assertEqual(data['error'], 'Invalid request method.')

    def test_generate_blog_invalid_json(self):
        """Test generate_blog with invalid JSON data."""
        response = self.client.post(
            reverse('generate-blog'),
            data='invalid json',
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.content)
        self.assertEqual(data['error'], 'Invalid JSON.')

    def test_generate_blog_missing_link(self):
        """Test generate_blog with missing link field."""
        response = self.client.post(
            reverse('generate-blog'),
            data=json.dumps({}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.content)
        self.assertEqual(data['error'], 'Invalid JSON.')

    @patch('blog_generator.views.yt_title')
    @patch('blog_generator.views.get_transcription')
    @patch('blog_generator.views.generate_blog_from_transcription')
    def test_generate_blog_success(self, mock_generate, mock_transcription, mock_title):
        """Test successful blog generation."""
        mock_title.return_value = 'Mocked Video Title'
        mock_transcription.return_value = 'This is a mocked transcription.'
        mock_generate.return_value = 'This is the generated blog content.'

        response = self.client.post(
            reverse('generate-blog'),
            data=json.dumps({'link': 'https://youtube.com/watch?v=test'}),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertEqual(data['content'], 'This is the generated blog content.')

        # Verify blog post was saved
        blog_post = BlogPost.objects.filter(user=self.user).first()
        self.assertIsNotNone(blog_post)
        self.assertEqual(blog_post.youtube_title, 'Mocked Video Title')
        self.assertEqual(blog_post.generated_content, 'This is the generated blog content.')

    @patch('blog_generator.views.yt_title')
    def test_generate_blog_youtube_error(self, mock_title):
        """Test blog generation with YouTube fetch error."""
        mock_title.side_effect = Exception('YouTube API error')

        response = self.client.post(
            reverse('generate-blog'),
            data=json.dumps({'link': 'https://youtube.com/watch?v=test'}),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 500)
        data = json.loads(response.content)
        self.assertIn('Failed to fetch YouTube video', data['error'])

    @patch('blog_generator.views.yt_title')
    @patch('blog_generator.views.get_transcription')
    def test_generate_blog_transcription_error(self, mock_transcription, mock_title):
        """Test blog generation with transcription error."""
        mock_title.return_value = 'Test Title'
        mock_transcription.return_value = None

        response = self.client.post(
            reverse('generate-blog'),
            data=json.dumps({'link': 'https://youtube.com/watch?v=test'}),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 500)
        data = json.loads(response.content)
        self.assertEqual(data['error'], 'Transcription failed.')

    @patch('blog_generator.views.yt_title')
    @patch('blog_generator.views.get_transcription')
    @patch('blog_generator.views.generate_blog_from_transcription')
    def test_generate_blog_generation_error(self, mock_generate, mock_transcription, mock_title):
        """Test blog generation with AI generation error."""
        mock_title.return_value = 'Test Title'
        mock_transcription.return_value = 'Test transcription'
        mock_generate.return_value = None

        response = self.client.post(
            reverse('generate-blog'),
            data=json.dumps({'link': 'https://youtube.com/watch?v=test'}),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 500)
        data = json.loads(response.content)
        self.assertEqual(data['error'], 'Blog generation failed.')
