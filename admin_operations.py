import json
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from sqlalchemy import or_
from extensions import db
from models import Admin, Log, Game, Team, Player, Tournament, Registration, Result, News, Match, SiteSetting
from services.ranking_service import calculate

bp = Blueprint('admin_ops', __name__, url_prefix='/admin/manage')

def audit(action, detail=''):
    db.session.add(Log(action=action, detail=detail))
    db.session.commit()

@bp.before_request
def require_admin():
    if not session.get('admin_id'):
        return redirect(url_for('login', next=request.path))

def page(title, subtitle, kind, **kwargs):
    return render_template('admin/manager.html', title=title, subtitle=subtitle, kind=kind, **kwargs)

@bp.get('/pendaftaran')
def registrations():
    q=request.args.get('q','').strip(); status=request.args.get('status',''); tid=request.args.get('tournament','')
    query=Registration.query
    if q: query=query.filter(or_(Registration.code.ilike('%'+q+'%'),Registration.team_name.ilike('%'+q+'%'),Registration.captain_name.ilike('%'+q+'%')))
    if status: query=query.filter_by(status=status)
    if tid:
        try: query=query.filter_by(tournament_id=int(tid))
        except ValueError: pass
    items=query.order_by(Registration.id.desc()).all()
    return page('Manajemen Pendaftaran','Verifikasi, terima, minta perbaikan, atau tolak pendaftaran peserta.','registrations',items=items,tournaments=Tournament.query.order_by(Tournament.name).all(),q=q,status=status,selected_tournament=tid)

@bp.post('/pendaftaran/<int:item_id>')
def registration_update(item_id):
    item=Registration.query.get_or_404(item_id); new=request.form.get('status','')
    if new not in ['Menunggu Verifikasi','Terverifikasi','Perlu Perbaikan','Ditolak','Dibatalkan']:
        flash('Status pendaftaran tidak valid.','error')
    else:
        item.status=new; db.session.commit(); audit('REGISTRATION_STATUS',f'{item.code}: {new}'); flash('Status pendaftaran diperbarui.','success')
    return redirect(url_for('admin_ops.registrations'))

@bp.get('/pertandingan')
def matches():
    items=Match.query.order_by(Match.scheduled_at,Match.id).all()
    return page('Jadwal & Bracket Pertandingan','Buat jadwal, pasangkan peserta, catat skor, dan tentukan pemenang.','matches',items=items,tournaments=Tournament.query.order_by(Tournament.name).all())

@bp.post('/pertandingan/simpan')
def match_save():
    mid=request.form.get('id')
    item=Match.query.get(int(mid)) if mid else Match()
    if not item: flash('Pertandingan tidak ditemukan.','error'); return redirect(url_for('admin_ops.matches'))
    try:
        item.tournament_id=int(request.form.get('tournament_id')); item.match_no=int(request.form.get('match_no') or 1)
        item.round_name=request.form.get('round_name',''); item.scheduled_at=request.form.get('scheduled_at','')
        item.participant_a=request.form.get('participant_a',''); item.participant_b=request.form.get('participant_b','')
        item.score_a=int(request.form.get('score_a') or 0); item.score_b=int(request.form.get('score_b') or 0)
        item.status=request.form.get('status','Terjadwal'); item.notes=request.form.get('notes','')
        item.winner=request.form.get('winner','')
        if item.status=='Selesai' and not item.winner:
            item.winner=item.participant_a if item.score_a>item.score_b else item.participant_b if item.score_b>item.score_a else ''
        if not mid: db.session.add(item)
        db.session.commit(); audit('MATCH_SAVE',f'{item.tournament.name}: {item.round_name} #{item.match_no}'); flash('Data pertandingan disimpan.','success')
    except (ValueError,TypeError):
        db.session.rollback(); flash('Periksa kembali data pertandingan.','error')
    return redirect(url_for('admin_ops.matches'))

@bp.post('/pertandingan/<int:item_id>/hapus')
def match_delete(item_id):
    item=Match.query.get_or_404(item_id); name=item.round_name; db.session.delete(item); db.session.commit(); audit('MATCH_DELETE',name); flash('Pertandingan dihapus.','success'); return redirect(url_for('admin_ops.matches'))

@bp.get('/hasil')
def results():
    return page('Manajemen Hasil','Input dan verifikasi hasil resmi. Hanya hasil terverifikasi dan dipublikasikan yang masuk ranking.','results',items=Result.query.order_by(Result.id.desc()).all(),tournaments=Tournament.query.order_by(Tournament.name).all(),games=Game.query.order_by(Game.sort_order).all())

@bp.post('/hasil/simpan')
def result_save():
    rid=request.form.get('id'); item=Result.query.get(int(rid)) if rid else Result()
    if not item: flash('Hasil tidak ditemukan.','error'); return redirect(url_for('admin_ops.results'))
    try:
        item.tournament_id=int(request.form.get('tournament_id')); item.game_code=request.form.get('game_code','')
        item.event_type=request.form.get('event_type','offline'); item.placement=int(request.form.get('placement') or 1)
        item.team_name=request.form.get('team_name',''); item.players_json=json.dumps([x.strip() for x in request.form.get('players','').splitlines() if x.strip()],ensure_ascii=False)
        item.verified=request.form.get('verified')=='on'; item.published=request.form.get('published')=='on'
        if not rid: db.session.add(item)
        db.session.commit(); audit('RESULT_SAVE',f'{item.team_name} posisi {item.placement}'); flash('Hasil disimpan. Ranking akan mengikuti hasil yang terverifikasi dan dipublikasikan.','success')
    except (ValueError,TypeError):
        db.session.rollback(); flash('Data hasil tidak valid.','error')
    return redirect(url_for('admin_ops.results'))

@bp.post('/hasil/<int:item_id>/hapus')
def result_delete(item_id):
    item=Result.query.get_or_404(item_id); name=item.team_name; db.session.delete(item); db.session.commit(); audit('RESULT_DELETE',name); flash('Hasil dihapus.','success'); return redirect(url_for('admin_ops.results'))

@bp.get('/komunitas')
def community():
    return page('Manajemen Komunitas','Kelola direktori tim, pemain, dan status Free Agent.','community',teams=Team.query.order_by(Team.name).all(),players=Player.query.order_by(Player.nickname).all(),games=Game.query.order_by(Game.sort_order).all())

@bp.post('/tim/simpan')
def team_save():
    tid=request.form.get('id'); item=Team.query.get(int(tid)) if tid else Team()
    if not item: flash('Tim tidak ditemukan.','error'); return redirect(url_for('admin_ops.community'))
    try:
        item.name=request.form.get('name','').strip(); item.tag=request.form.get('tag','').strip(); item.game_id=int(request.form.get('game_id'))
        item.region=request.form.get('region',''); item.tier=request.form.get('tier','Unranked'); item.status=request.form.get('status','Aktif')
        if not item.name: raise ValueError()
        if not tid: db.session.add(item)
        db.session.commit(); audit('TEAM_SAVE',item.name); flash('Data tim disimpan.','success')
    except (ValueError,TypeError):
        db.session.rollback(); flash('Nama tim dan game wajib diisi.','error')
    return redirect(url_for('admin_ops.community'))

@bp.post('/tim/<int:item_id>/hapus')
def team_delete(item_id):
    item=Team.query.get_or_404(item_id); name=item.name; db.session.delete(item); db.session.commit(); audit('TEAM_DELETE',name); flash('Tim dihapus.','success'); return redirect(url_for('admin_ops.community'))

@bp.post('/pemain/simpan')
def player_save():
    pid=request.form.get('id'); item=Player.query.get(int(pid)) if pid else Player()
    if not item: flash('Pemain tidak ditemukan.','error'); return redirect(url_for('admin_ops.community'))
    item.name=request.form.get('name','').strip(); item.nickname=request.form.get('nickname','').strip(); item.region=request.form.get('region','')
    item.looking_for_team=request.form.get('looking_for_team')=='on'
    if not item.name or not item.nickname: flash('Nama dan nickname wajib diisi.','error')
    else:
        if not pid: db.session.add(item)
        db.session.commit(); audit('PLAYER_SAVE',item.nickname); flash('Data pemain disimpan.','success')
    return redirect(url_for('admin_ops.community'))

@bp.post('/pemain/<int:item_id>/hapus')
def player_delete(item_id):
    item=Player.query.get_or_404(item_id); name=item.nickname; db.session.delete(item); db.session.commit(); audit('PLAYER_DELETE',name); flash('Pemain dihapus.','success'); return redirect(url_for('admin_ops.community'))

@bp.get('/ranking')
def ranking():
    games=Game.query.order_by(Game.sort_order).all(); selected=request.args.get('game',games[0].code if games else 'MLBB')
    return page('Ranking Komunitas','Peringkat dihitung otomatis dari hasil yang sudah diverifikasi dan dipublikasikan.','ranking',data=calculate(selected),games=games,selected=selected)

@bp.get('/publikasi')
def publication():
    return page('Publikasi Website','Kelola berita, status tayang, dan konten website publik.','publication',items=News.query.order_by(News.id.desc()).all())

@bp.post('/publikasi/simpan')
def news_save():
    nid=request.form.get('id'); item=News.query.get(int(nid)) if nid else News()
    if not item: flash('Berita tidak ditemukan.','error'); return redirect(url_for('admin_ops.publication'))
    title=request.form.get('title','').strip()
    if not title: flash('Judul berita wajib diisi.','error'); return redirect(url_for('admin_ops.publication'))
    slug='-'.join(''.join(ch.lower() if ch.isalnum() else ' ' for ch in title).split())
    if News.query.filter(News.slug==slug,News.id!=item.id).first(): slug += '-'+str(item.id or 'baru')
    item.title=title; item.slug=slug; item.summary=request.form.get('summary',''); item.body=request.form.get('body',''); item.category=request.form.get('category','Berita'); item.published=request.form.get('published')=='on'
    if not nid: db.session.add(item)
    db.session.commit(); audit('NEWS_SAVE',title); flash('Konten berita disimpan.','success'); return redirect(url_for('admin_ops.publication'))

@bp.post('/publikasi/<int:item_id>/hapus')
def news_delete(item_id):
    item=News.query.get_or_404(item_id); title=item.title; db.session.delete(item); db.session.commit(); audit('NEWS_DELETE',title); flash('Berita dihapus.','success'); return redirect(url_for('admin_ops.publication'))

@bp.get('/pengaturan')
def settings():
    return page('Pengaturan Sistem','Kelola katalog game, profil admin, pengaturan situs, dan audit aktivitas.','settings',games=Game.query.order_by(Game.sort_order).all(),settings={x.key:x.value for x in SiteSetting.query.all()},admins=Admin.query.all(),logs=Log.query.order_by(Log.id.desc()).limit(100).all())

@bp.post('/pengaturan/game/<int:game_id>')
def game_update(game_id):
    item=Game.query.get_or_404(game_id); item.active=request.form.get('active')=='on'; db.session.commit(); audit('GAME_UPDATE',f'{item.code}: aktif={item.active}'); flash('Status game diperbarui.','success'); return redirect(url_for('admin_ops.settings'))

@bp.post('/pengaturan/situs')
def site_settings_save():
    for key in ['site_name','site_tagline','contact_whatsapp','contact_email','public_registration']:
        item=SiteSetting.query.filter_by(key=key).first()
        if not item: item=SiteSetting(key=key); db.session.add(item)
        item.value=request.form.get(key,'')
    db.session.commit(); audit('SITE_SETTINGS','Pengaturan situs diperbarui'); flash('Pengaturan situs disimpan.','success'); return redirect(url_for('admin_ops.settings'))

@bp.post('/pengaturan/password')
def password_change():
    admin=Admin.query.get(session.get('admin_id'))
    if not admin or not admin.check_password(request.form.get('current_password','')):
        flash('Password saat ini tidak sesuai.','error'); return redirect(url_for('admin_ops.settings'))
    new=request.form.get('new_password','')
    if len(new)<10 or new!=request.form.get('confirm_password',''):
        flash('Password baru minimal 10 karakter dan konfirmasi harus sama.','error'); return redirect(url_for('admin_ops.settings'))
    admin.set_password(new); db.session.commit(); audit('PASSWORD_CHANGE',admin.username); flash('Password admin berhasil diganti.','success'); return redirect(url_for('admin_ops.settings'))
