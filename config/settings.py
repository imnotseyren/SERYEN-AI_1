
"""
SERYEN AI — Application Settings

Central configuration for the SERYEN system.
"""

import os


# =====================================================
# APPLICATION
# =====================================================

APP_NAME = "SERYEN AI"
APP_VERSION = "0.1.0"
APP_ENVIRONMENT = os.getenv(
    "SERYEN_ENVIRONMENT",
    "development"
)

DEBUG = APP_ENVIRONMENT == "development"


# =====================================================
# API
# =====================================================

API_HOST = os.getenv("SERYEN_HOST", "127.0.0.1")

API_PORT = int(
    os.getenv("SERYEN_PORT", "8000")
)


# =====================================================
# MODEL
# =====================================================

MODEL_CACHE_DIRECTORY = os.getenv(
    "SERYEN_MODEL_CACHE",
    "./model_cache"
)

MAX_NEW_TOKENS = 512


# =====================================================
# SECURITY
# =====================================================

ALLOW_PUBLIC_ACCESS = False

MAX_MESSAGE_LENGTH = 4000


# =====================================================
# PROJECT
# =====================================================

PROJECT_NAME = "SERYEN"
DEVELOPER = "ORION"
CREATOR = "Seyren Grey"

MOTTO = "Beyond Answers. Towards Understanding."
