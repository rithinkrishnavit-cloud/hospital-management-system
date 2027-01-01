from pathlib import Path

import os
from dotenv import load_dotenv

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Secret key for cryptographic signing (keep secret in production!)
SECRET_KEY = "django-insecure-c_zegrldoivtgy&y59ht$5b@2$!(%h@w%qa*ys79z)%)=8xc_z"

# Debug mode - shows detailed errors (disable in production)
DEBUG = True

# Hosts allowed to serve this site
ALLOWED_HOSTS = []

# All Django apps used in this project
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "departments",
    "doctors",
    "patients",
    "appointments",
    "medical_records",
    "prescriptions",
    "reports",
    "ai_assistant",
]

# Custom user model
AUTH_USER_MODEL = "accounts.User"

# Middleware processes requests/responses (order matters)
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# Root URL configuration module
ROOT_URLCONF = "core.urls"

# Template engine settings
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# WSGI application for production deployment
WSGI_APPLICATION = "core.wsgi.application"

# Database configuration (SQLite for development)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "hms_db",
        "USER": "postgres",
        "PASSWORD": "psql31",
        "HOST": "localhost",
        "PORT": "5432",
    }
}

# Password validation rules
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Internationalization settings
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Static files (CSS, JS, images)
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

# User uploaded files
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
