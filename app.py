import os,re,json,secrets
from pathlib import Path
from functools import wraps
from sqlalchemy import inspect,text
from flask import Flask,render_template,request,redirect,url_for,flash,session,send_from_directory
from config import Config
from extensions import db,csrf,limiter
from models import Admin,Log,Game,Team,Player,Tournament,Registration,Result,News,SiteSetting,Match
from services.ranking_service import calculate
from services.upload_service import upload_team_logo
from admin_operations import bp as admin_ops_bp
GAMES=[('MLBB','Mobile Legends: Bang Bang',1),('FF','Free Fire',0),('PUBGM','PUBG Mobile',0),('MCGG','Magic Chess Go Go',1),('EFOOTBALL','eFootball Mobile',0),('HOK','Honor of Kings',0)]
def create_app():
 app=Flask(__name__,instance_relative_config=True); app.config.from_object(Config); Path(app.instance_path).mkdir(parents=True,exist_ok=True); db.init_app(app); csrf.init_app(app); limiter.init_app(app); app.register_blueprint(admin_ops_bp)
 def log(a,d=''): db.session.add(Log(action=a,detail=d)); db.session.commit()
 def admin(fn):
  @wraps(fn)
  def w(*a,**k):
   if not session.get('admin_id'): return redirect(url_for('login',next=request.path))
   return fn(*a,**k)
  return w
 @app.get('/assets/<path:filename>')
 def assets(filename): return send_from_directory(Path(__file__).parent/'assets',filename)
 @app.get('/')
 def home():
  upcoming_matches=Match.query.filter_by(status='Terjadwal').order_by(Match.id.asc()).limit(4).all()
  latest_results=Result.query.filter_by(verified=True,published=True).order_by(Result.id.desc()).limit(5).all()
  return render_template('home.html',games=Game.query.filter_by(active=True).order_by(Game.sort_order).all(),teams=Team.query.order_by(Team.rating.desc()).limit(4).all(),tournaments=Tournament.query.filter_by(published=True).order_by(Tournament.id.desc()).limit(4).all(),news=News.query.filter_by(published=True).order_by(News.id.desc()).limit(3).all(),ranking=calculate('MLBB'),upcoming_matches=upcoming_matches,latest_results=latest_results,player_count=Player.query.count(),team_count=Team.query.count(),tournament_count=Tournament.query.filter_by(published=True).count())
 @app.get('/turnamen')
 def tournaments(): return render_template('list.html',title='Turnamen BGC',items=Tournament.query.filter_by(published=True).all(),kind='turnamen',games=Game.query.all())
 @app.get('/turnamen/<slug>')
 def tournament_detail(slug):
  t=Tournament.query.filter_by(slug=slug,published=True).first_or_404(); return render_template('detail.html',item=t)
 @app.get('/tim')
 def teams(): return render_template('list.html',title='Direktori Tim',items=Team.query.all(),kind='tim',games=Game.query.all())
 @app.get('/pemain')
 def players(): return render_template('list.html',title='Direktori Pemain',items=Player.query.all(),kind='pemain',games=Game.query.all())
 @app.get('/ranking')
 def ranking():
  game=request.args.get('game','MLBB'); return render_template('ranking.html',data=calculate(game),games=Game.query.all(),selected=game)
 @app.get('/hasil')
 def results(): return render_template('results.html',items=Result.query.filter_by(verified=True,published=True).all())
 @app.get('/berita')
 def news(): return render_template('list.html',title='Berita BGC',items=News.query.filter_by(published=True).all(),kind='berita',games=[])
 @app.route('/kontak',methods=['GET','POST'])
 def contact():
  if request.method=='POST': flash('Pesan diterima. Admin BGC akan menindaklanjuti melalui kontak yang diberikan.','success'); return redirect('/kontak')
  return render_template('contact.html')
 @app.get('/tentang')
 def about(): return render_template('static.html',title='Tentang Kami',body='Borneo Gaming Community — The Community Arena.')
 @app.route('/daftar/<slug>',methods=['GET','POST'])
 def register(slug):
  t=Tournament.query.filter_by(slug=slug,published=True).first_or_404()
  public_registration=SiteSetting.query.filter_by(key='public_registration').first()
  if public_registration and public_registration.value!='1':
   flash('Pendaftaran publik sedang dinonaktifkan oleh administrator.','error'); return redirect('/turnamen')
  if request.method=='POST':
   r=Registration(code='BGC-'+secrets.token_hex(4).upper(),tournament_id=t.id,team_name=request.form.get('team_name'),captain_name=request.form.get('captain_name'),whatsapp=request.form.get('whatsapp'),region=request.form.get('region'),players_json=json.dumps([x.strip() for x in request.form.get('players','').splitlines() if x.strip()])); db.session.add(r); db.session.commit(); return render_template('success.html',entry=r)
  return render_template('register.html',item=t)
 @app.route('/admin/login',methods=['GET','POST'])
 @limiter.limit('5 per minute',methods=['POST'])
 def login():
  if session.get('admin_id'): return redirect('/admin')
  if request.method=='POST':
   u=Admin.query.filter_by(username=request.form.get('username','').strip()).first()
   if u and u.is_active and u.check_password(request.form.get('password','')):
    session.clear(); session['admin_id']=u.id; log('LOGIN',u.username); return redirect('/admin')
   flash('Username atau password salah.','error')
  return render_template('admin/login.html')
 @app.post('/admin/logout')
 @admin
 def logout(): log('LOGOUT',str(session.get('admin_id'))); session.clear(); return redirect('/admin/login')
 @app.get('/admin')
 @admin
 def dashboard():
  active=Tournament.query.filter(Tournament.status=='Sedang Berlangsung').order_by(Tournament.id.desc()).first()
  top_teams=Team.query.order_by(Team.rating.desc()).limit(3).all()
  top_players=calculate('MLBB')['players'][:3]
  return render_template('admin/dashboard.html',counts={'Pemain':Player.query.count(),'Tim':Team.query.count(),'Turnamen':Tournament.query.count(),'Pertandingan':Match.query.count()+Result.query.count(),'Menunggu Verifikasi':Registration.query.filter_by(status='Menunggu Verifikasi').count()},logs=Log.query.order_by(Log.id.desc()).limit(8).all(),active=active,top_teams=top_teams,top_players=top_players,games=Game.query.filter_by(active=True).order_by(Game.sort_order).all(),news=News.query.order_by(News.id.desc()).limit(3).all(),upcoming_matches=Match.query.filter_by(status='Terjadwal').order_by(Match.id.asc()).limit(5).all(),latest_results=Result.query.order_by(Result.id.desc()).limit(5).all())
 @app.get('/admin/turnamen')
 @admin
 def admin_tournaments():
  query=request.args.get('q','').strip()
  game=request.args.get('game','')
  status=request.args.get('status','')
  mode=request.args.get('mode','')
  page=max(1,int(request.args.get('page',1) or 1))
  q=Tournament.query
  if query: q=q.filter(Tournament.name.ilike('%'+query+'%'))
  if game: q=q.filter(Tournament.game_id==int(game))
  if status: q=q.filter(Tournament.status==status)
  if mode: q=q.filter(Tournament.mode==mode)
  total=q.count()
  pages=max(1,(total+9)//10)
  page=min(page,pages)
  items=q.order_by(Tournament.id.desc()).offset((page-1)*10).limit(10).all()
  return render_template('admin/tournament_list.html',items=items,games=Game.query.order_by(Game.sort_order).all(),query=query,selected_game=game,selected_status=status,selected_mode=mode,page=page,pages=pages,total=total,
   total_tournaments=Tournament.query.count(),
   active_registrations=Registration.query.filter(Registration.status!='Ditolak').count(),
   ongoing=Tournament.query.filter_by(status='Sedang Berlangsung').count(),
   completed=Tournament.query.filter_by(status='Selesai').count())
 @app.get('/admin/turnamen/<int:tournament_id>')
 @admin
 def admin_tournament_detail(tournament_id):
  item=Tournament.query.get_or_404(tournament_id)
  registrations=Registration.query.filter_by(tournament_id=item.id).order_by(Registration.id.desc()).all()
  results=Result.query.filter_by(tournament_id=item.id).order_by(Result.placement).all()
  return render_template('admin/tournament_detail.html',item=item,registrations=registrations,results=results)
 @app.get('/admin/kompetisi')
 @admin
 def admin_competition():
  tournaments=Tournament.query.order_by(Tournament.id.desc()).limit(5).all()
  total_registrations=Registration.query.filter(Registration.status!='Ditolak').count()
  game_stats=[]
  for game in Game.query.order_by(Game.sort_order).all():
   game_stats.append({'game':game,'count':Tournament.query.filter_by(game_id=game.id).count()})
  activity=Log.query.order_by(Log.id.desc()).limit(5).all()
  return render_template('admin/competition.html',
   total_tournaments=Tournament.query.count(),
   active_registrations=total_registrations,
   total_matches=Result.query.count(),
   total_results=Result.query.filter_by(verified=True).count(),
   participant_counts={item.id:Registration.query.filter_by(tournament_id=item.id).count() for item in tournaments},
   tournaments=tournaments,
   game_stats=game_stats,
   activity=activity)
 @app.get('/admin/komunitas')
 @admin
 def admin_community():
  return render_template('admin/section.html',section='komunitas',title='Komunitas',subtitle='Kelola direktori tim, pemain, dan free agent.',cards=[('Tim','Lihat direktori dan tambah tim','/admin/tim','users'),('Tambah Tim','Daftarkan tim komunitas','/admin/tim/tambah','plus'),('Pemain','Lihat direktori pemain','/admin/pemain','user'),('Free Agent','Pemain yang mencari tim','/admin/free-agent','search')])
 @app.get('/admin/tim')
 @admin
 def admin_teams(): return render_template('admin/table.html',title='Data Tim',subtitle='Direktori tim komunitas BGC.',kind='teams',items=Team.query.order_by(Team.name).all())
 @app.get('/admin/pemain')
 @admin
 def admin_players(): return render_template('admin/table.html',title='Data Pemain',subtitle='Direktori pemain BGC.',kind='players',items=Player.query.order_by(Player.nickname).all())
 @app.get('/admin/free-agent')
 @admin
 def admin_free_agents(): return render_template('admin/table.html',title='Free Agent',subtitle='Pemain yang sedang mencari tim.',kind='freeagents',items=Player.query.filter_by(looking_for_team=True).order_by(Player.nickname).all())
 @app.get('/admin/pertandingan')
 @admin
 def admin_matches(): return render_template('admin/table.html',title='Pertandingan',subtitle='Daftar catatan hasil pertandingan. Input hasil melalui menu Hasil.',kind='matches',items=Result.query.order_by(Result.id.desc()).all())
 @app.get('/admin/ranking')
 @admin
 def admin_ranking():
  game=request.args.get('game','MLBB'); return render_template('admin/ranking.html',data=calculate(game),games=Game.query.order_by(Game.sort_order).all(),selected=game)
 @app.get('/admin/publikasi')
 @admin
 def admin_publication():
  return render_template('admin/section.html',section='publikasi',title='Publikasi',subtitle='Kelola berita dan konten yang tampil di website publik.',cards=[('Berita Baru','Tulis dan publikasikan berita','/admin/berita/tambah','news'),('Daftar Berita','Lihat konten yang sudah tersimpan','/admin/berita','list')])
 @app.get('/admin/berita')
 @admin
 def admin_news(): return render_template('admin/table.html',title='Konten Berita',subtitle='Konten berita BGC.',kind='news',items=News.query.order_by(News.id.desc()).all())
 @app.get('/admin/pengaturan')
 @admin
 def admin_settings(): return render_template('admin/settings.html',logs=Log.query.order_by(Log.id.desc()).limit(100).all(),admins=Admin.query.all())
 @app.route('/admin/tim/tambah',methods=['GET','POST'])
 @admin
 def team_add():
  if request.method=='POST':
   t=Team(name=request.form.get('name'),tag=request.form.get('tag'),game_id=int(request.form.get('game_id')),region=request.form.get('region'),tier=request.form.get('tier','Unranked')); f=request.files.get('logo')
   if f and f.filename:
    try:t.logo_url=upload_team_logo(f,t.name)
    except Exception as e:flash(str(e),'error'); return render_template('team_form.html',games=Game.query.all())
   db.session.add(t); db.session.commit(); log('TEAM_ADD',t.name); return redirect('/admin/tim')
  return render_template('team_form.html',games=Game.query.all())
 @app.route('/admin/turnamen/tambah',methods=['GET','POST'])
 @admin
 def tournament_add():
  if request.method=='POST':
   name=request.form.get('name'); slug=re.sub(r'[^a-z0-9-]+','-',name.lower()).strip('-'); extra={k:v for k,v in request.form.items() if k.startswith(('reg_','event_','capacity_','location_','rule_','prize_','tech_','poster_'))}; t=Tournament(name=name,slug=slug,game_id=int(request.form.get('game_id')),format=request.form.get('format'),mode=request.form.get('mode'),event_type=request.form.get('event_type'),description=request.form.get('description'),prize=request.form.get('prize'),fee=int(request.form.get('fee') or 0),status=request.form.get('status'),published=request.form.get('published')=='on',extra_json=json.dumps(extra,ensure_ascii=False)); db.session.add(t); db.session.commit(); log('TOURNAMENT_ADD',name); return redirect('/admin/turnamen/'+str(t.id))
  return render_template('tournament_form.html',games=Game.query.all())
 @app.get('/admin/pendaftaran')
 @admin
 def registrations(): return render_template('registrations.html',items=Registration.query.order_by(Registration.id.desc()).all())
 @app.post('/admin/pendaftaran/<int:i>')
 @admin
 def reg_update(i):
  r=Registration.query.get_or_404(i); r.status=request.form.get('status'); db.session.commit(); log('REGISTRATION_STATUS',r.code); return redirect('/admin/pendaftaran')
 @app.route('/admin/hasil',methods=['GET','POST'])
 @admin
 def admin_results():
  if request.method=='POST':
   r=Result(tournament_id=int(request.form['tournament_id']),game_code=request.form['game_code'],event_type=request.form['event_type'],placement=int(request.form['placement']),team_name=request.form.get('team_name'),players_json=json.dumps([x.strip() for x in request.form.get('players','').splitlines() if x.strip()]),verified=request.form.get('verified')=='on',published=request.form.get('published')=='on'); db.session.add(r); db.session.commit(); log('RESULT_ADD',r.team_name or 'hasil'); return redirect('/admin/hasil')
  return render_template('admin_results.html',items=Result.query.order_by(Result.id.desc()).all(),tournaments=Tournament.query.all())
 @app.route('/admin/berita/tambah',methods=['GET','POST'])
 @admin
 def news_add():
  if request.method=='POST':
   title=request.form.get('title'); slug=re.sub(r'[^a-z0-9-]+','-',title.lower()).strip('-'); n=News(title=title,slug=slug,summary=request.form.get('summary'),body=request.form.get('body'),category=request.form.get('category'),published=request.form.get('published')=='on'); db.session.add(n); db.session.commit(); log('NEWS_ADD',title); return redirect('/admin/berita')
  return render_template('news_form.html')

 @app.route('/admin/import-bkb-season3',methods=['GET','POST'])
 @admin
 def import_bkb_season3():
  if request.method=='POST':
   from openpyxl import load_workbook
   from werkzeug.utils import secure_filename
   import io
   sheet=request.files.get('spreadsheet')
   poster=request.files.get('poster')
   if not sheet or not sheet.filename.lower().endswith('.xlsx'):
    flash('Pilih file Excel .xlsx yang benar.','error'); return redirect(request.path)
   game=Game.query.filter_by(code='MLBB').first()
   if not game:
    flash('Game MLBB belum tersedia di katalog.','error'); return redirect(request.path)
   slug='bkb-tournament-mlbb-season-3-kubar-2026'
   t=Tournament.query.filter_by(slug=slug).first()
   if not t:
    poster_url=''
    if poster and poster.filename:
     folder=Path(app.static_folder)/'uploads'; folder.mkdir(parents=True,exist_ok=True)
     ext=Path(secure_filename(poster.filename)).suffix.lower()
     if ext not in ['.png','.jpg','.jpeg','.webp']:
      flash('Poster harus PNG, JPG, JPEG, atau WEBP.','error'); return redirect(request.path)
     filename='bkb-mlbb-season-3-2026'+ext; poster.save(str(folder/filename)); poster_url='/static/uploads/'+filename
    extra={
     'category':'Kompetisi Utama','competition_type':'offline',
     'registration_start':'2026-12-26','registration_end':'2026-12-29',
     'event_start':'2026-12-30','event_end':'2026-12-31',
     'location':'TGM Business Center, Kabupaten Kutai Barat',
     'capacity':'64 Tim','team_count':'19','registered_players':'107',
     'prize_1':'Rp4.000.000 + Trofi + Sertifikat',
     'prize_2':'Rp3.000.000 + Trofi + Sertifikat',
     'prize_3':'Rp2.000.000 + Trofi + Sertifikat',
     'prize_4':'Rp1.000.000 + Trofi + Sertifikat',
     'prize_5_16':'Rp500.000 + Sertifikat',
     'poster_url':poster_url,
     'rules_summary':'Kompetisi MLBB format Squad, offline. Pendaftaran gratis. Kuota maksimal 64 tim.'
    }
    t=Tournament(name='BKB Tournament Mobile Legends Season 3',slug=slug,game_id=game.id,event_type='offline',mode='Offline',format='Squad 5 pemain + cadangan',description='BKB Tournament Mobile Legends Season 3 tingkat Kabupaten Kutai Barat. Diselenggarakan di TGM Business Center pada 30–31 Desember 2026.',prize='Juara 1 Rp4.000.000; Juara 2 Rp3.000.000; Juara 3 Rp2.000.000; Juara 4 Rp1.000.000; Juara 5–16 Rp500.000.',fee=0,status='Pendaftaran Ditutup',published=True,extra_json=json.dumps(extra,ensure_ascii=False))
    db.session.add(t); db.session.flush()
   try:
    book=load_workbook(io.BytesIO(sheet.read()),read_only=True,data_only=True)
    ws=book['Data Pendaftaran'] if 'Data Pendaftaran' in book.sheetnames else book.active
    headers=[str(x or '').strip() for x in next(ws.iter_rows(min_row=1,max_row=1,values_only=True))]
    col={name:i for i,name in enumerate(headers)}
    created=0; skipped=0
    for row in ws.iter_rows(min_row=2,values_only=True):
     team_name=str(row[0] or '').strip() if row else ''
     if not team_name: continue
     exists=Registration.query.filter_by(tournament_id=t.id,team_name=team_name).first()
     if exists: skipped+=1; continue
     roster=[]
     for head,i in col.items():
      if ' - IGN MLBB' not in head: continue
      prefix=head.split(' - IGN MLBB')[0]
      ign=str(row[i] or '').strip() if i<len(row) and row[i] else ''
      if not ign: continue
      def val(suffix):
       j=col.get(prefix+' - '+suffix)
       return str(row[j]).strip() if j is not None and j<len(row) and row[j] not in (None,'') else ''
      roster.append({'nickname':ign,'user_id':val('User ID'),'server_id':val('Server ID'),'role':val('Role')})
     if not roster: continue
     code='BKB-S3-'+re.sub(r'[^A-Z0-9]+','-',team_name.upper()).strip('-')[:18]
     if Registration.query.filter_by(code=code).first(): code+='-'+secrets.token_hex(2).upper()
     db.session.add(Registration(code=code,tournament_id=t.id,team_name=team_name,captain_name=roster[0]['nickname'],region='Kabupaten Kutai Barat',players_json=json.dumps(roster,ensure_ascii=False),status='Menunggu Verifikasi'))
     created+=1
    db.session.commit()
    log('BKB_S3_IMPORT',f'{created} tim diimpor; {skipped} tim dilewati karena sudah ada.')
    flash(f'Impor selesai: {created} tim baru, {skipped} tim sudah ada. Semua pendaftaran berstatus Menunggu Verifikasi.','success')
    return redirect('/admin/pendaftaran')
   except Exception as exc:
    db.session.rollback()
    flash('Impor gagal. Periksa format Excel dan coba lagi.','error')
    app.logger.exception('BKB Season 3 import failed: %s',exc)
    return redirect(request.path)
  return render_template('admin/import_bkb.html')
 @app.cli.command('init-db')
 def init_db():
  db.create_all()
  for i,(c,n,a) in enumerate(GAMES):
   if not Game.query.filter_by(code=c).first():db.session.add(Game(code=c,name=n,active=bool(a),sort_order=i+1))
  db.session.commit(); print('BGC database initialized.')
 @app.cli.command('create-admin')
 def create_admin():
  import getpass
  name=os.getenv('ADMIN_USERNAME','admin'); pw=getpass.getpass('Password admin: ')
  if not pw or Admin.query.filter_by(username=name).first(): raise SystemExit('Password kosong atau username sudah ada.')
  u=Admin(username=name); u.set_password(pw); db.session.add(u); db.session.commit(); print('Admin created.')
 with app.app_context():
  db.create_all()
  if 'extra_json' not in [c['name'] for c in inspect(db.engine).get_columns('tournament')]:
   with db.engine.begin() as conn: conn.execute(text("ALTER TABLE tournament ADD COLUMN extra_json TEXT DEFAULT '{}'"))
  if not Game.query.first():
   for i,(c,n,a) in enumerate(GAMES):db.session.add(Game(code=c,name=n,active=bool(a),sort_order=i+1))
   db.session.commit()
  pw=os.getenv('ADMIN_INITIAL_PASSWORD'); name=os.getenv('ADMIN_USERNAME','admin')
  if pw and not Admin.query.filter_by(username=name).first():u=Admin(username=name);u.set_password(pw);db.session.add(u);db.session.commit()
 return app
app=create_app()
