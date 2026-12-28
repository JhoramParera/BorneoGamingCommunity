import os
from pathlib import Path
class Config:
 SECRET_KEY=os.getenv('SECRET_KEY','local-dev-only-change-me')
 SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL',f"sqlite:///{Path(__file__).parent/'instance'/'bgc.db'}").replace('postgres://','postgresql://',1)
 SQLALCHEMY_TRACK_MODIFICATIONS=False
 MAX_CONTENT_LENGTH=5*1024*1024
 SESSION_COOKIE_HTTPONLY=True
 SESSION_COOKIE_SAMESITE='Lax'
 SESSION_COOKIE_SECURE=os.getenv('COOKIE_SECURE','false')=='true'
