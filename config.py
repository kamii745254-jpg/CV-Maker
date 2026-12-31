
import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key-change-later"

    if os.environ.get("VERCEL"):
        SQLALCHEMY_DATABASE_URI = "sqlite:////tmp/cv-maker.db"
    else:
        SQLALCHEMY_DATABASE_URI = "sqlite:///cv_maker.db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
