import os,re,uuid,base64,requests
from io import BytesIO
from PIL import Image
def upload_team_logo(file,name):
 raw=file.read()
 if len(raw)>5*1024*1024: raise ValueError('Logo maksimal 5 MB.')
 try: im=Image.open(BytesIO(raw)); im.verify(); im=Image.open(BytesIO(raw))
 except Exception as e: raise ValueError('File gambar tidak valid.') from e
 ext={'PNG':'png','JPEG':'jpg','WEBP':'webp'}.get(im.format)
 if not ext: raise ValueError('Gunakan PNG, JPG, atau WebP.')
 if im.width>3000 or im.height>3000: raise ValueError('Dimensi maksimal 3000x3000.')
 token=os.getenv('GITHUB_TOKEN')
 if not token: raise RuntimeError('GITHUB_TOKEN belum diatur pada hosting.')
 repo=os.getenv('GITHUB_REPOSITORY','JhoramParera/BorneoGamingCommunity'); branch=os.getenv('GITHUB_BRANCH','main'); slug=re.sub(r'[^a-z0-9-]+','-',name.lower()).strip('-') or 'team'; path=f'assets/uploads/team-logos/{slug}-{uuid.uuid4().hex[:8]}.{ext}'
 r=requests.put(f'https://api.github.com/repos/{repo}/contents/{path}',headers={'Authorization':f'Bearer {token}','Accept':'application/vnd.github+json'},json={'message':f'Upload team logo {slug}','content':base64.b64encode(raw).decode(),'branch':branch},timeout=25)
 if r.status_code not in (200,201): raise RuntimeError(f'GitHub upload gagal: HTTP {r.status_code}')
 return f'https://raw.githubusercontent.com/{repo}/{branch}/{path}'
