from datetime import timedelta
class Config:
    SECRET_KEY='devkey123'
    SQLALCHEMY_DATABASE_URI='sqlite:///users.db'
    SQLALCHEMY_TRACK_MODIFICATIONS=False
    DEBUG=True
    TESTING=True
    SESSION_COOKIE_HTTPONLY=True
    SESSION_COOKIE_SECURE=False
    SESSION_COOKIE_SAMESITE='Lax'
    REMEMBER_COOKIE_DURATION=timedelta(days=7)
