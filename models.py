from datetime import datetime,timezone
from werkzeug.security import generate_password_hash,check_password_hash
from extensions import db
from sqlalchemy import inspect,text
now=lambda:datetime.now(timezone.utc)
class Admin(db.Model):
 id=db.Column(db.Integer,primary_key=True); username=db.Column(db.String(80),unique=True); password_hash=db.Column(db.String(255)); is_active=db.Column(db.Boolean,default=True)
 def set_password(self,p): self.password_hash=generate_password_hash(p)
 def check_password(self,p): return check_password_hash(self.password_hash,p)
class Log(db.Model):
 id=db.Column(db.Integer,primary_key=True); action=db.Column(db.String(100)); detail=db.Column(db.Text); created_at=db.Column(db.DateTime(timezone=True),default=now)
class Game(db.Model):
 id=db.Column(db.Integer,primary_key=True); code=db.Column(db.String(20),unique=True); name=db.Column(db.String(120)); active=db.Column(db.Boolean,default=False); sort_order=db.Column(db.Integer)
class Team(db.Model):
 id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(120)); tag=db.Column(db.String(8)); game_id=db.Column(db.Integer,db.ForeignKey('game.id')); region=db.Column(db.String(100)); logo_url=db.Column(db.String(500)); tier=db.Column(db.String(30),default='Unranked'); rating=db.Column(db.Integer,default=0); status=db.Column(db.String(30),default='Aktif'); game=db.relationship('Game')
class Player(db.Model):
 id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(120)); nickname=db.Column(db.String(80)); region=db.Column(db.String(100)); looking_for_team=db.Column(db.Boolean,default=False)
class Tournament(db.Model):
 id=db.Column(db.Integer,primary_key=True); slug=db.Column(db.String(180),unique=True); name=db.Column(db.String(180)); game_id=db.Column(db.Integer,db.ForeignKey('game.id')); event_type=db.Column(db.String(20),default='offline'); mode=db.Column(db.String(20)); format=db.Column(db.String(30)); description=db.Column(db.Text); prize=db.Column(db.String(120)); fee=db.Column(db.Integer,default=0); status=db.Column(db.String(40)); published=db.Column(db.Boolean,default=False); extra_json=db.Column(db.Text,default='{}'); game=db.relationship('Game')
class Registration(db.Model):
 id=db.Column(db.Integer,primary_key=True); code=db.Column(db.String(30),unique=True); tournament_id=db.Column(db.Integer,db.ForeignKey('tournament.id')); team_name=db.Column(db.String(120)); captain_name=db.Column(db.String(120)); whatsapp=db.Column(db.String(40)); region=db.Column(db.String(100)); players_json=db.Column(db.Text,default='[]'); status=db.Column(db.String(30),default='Menunggu Verifikasi'); tournament=db.relationship('Tournament')
class Result(db.Model):
 id=db.Column(db.Integer,primary_key=True); tournament_id=db.Column(db.Integer,db.ForeignKey('tournament.id')); game_code=db.Column(db.String(20)); event_type=db.Column(db.String(20)); placement=db.Column(db.Integer); team_name=db.Column(db.String(120)); players_json=db.Column(db.Text,default='[]'); verified=db.Column(db.Boolean,default=False); published=db.Column(db.Boolean,default=False); tournament=db.relationship('Tournament')
class News(db.Model):
 id=db.Column(db.Integer,primary_key=True); slug=db.Column(db.String(180),unique=True); title=db.Column(db.String(200)); summary=db.Column(db.Text); body=db.Column(db.Text); category=db.Column(db.String(80)); published=db.Column(db.Boolean,default=False)

class Match(db.Model):
 id=db.Column(db.Integer,primary_key=True); tournament_id=db.Column(db.Integer,db.ForeignKey('tournament.id'),nullable=False); round_name=db.Column(db.String(80)); match_no=db.Column(db.Integer,default=1); scheduled_at=db.Column(db.String(40)); participant_a=db.Column(db.String(120)); participant_b=db.Column(db.String(120)); score_a=db.Column(db.Integer,default=0); score_b=db.Column(db.Integer,default=0); winner=db.Column(db.String(120)); status=db.Column(db.String(30),default='Terjadwal'); notes=db.Column(db.Text); tournament=db.relationship('Tournament')
class SiteSetting(db.Model):
 id=db.Column(db.Integer,primary_key=True); key=db.Column(db.String(100),unique=True,nullable=False); value=db.Column(db.Text,default='')
