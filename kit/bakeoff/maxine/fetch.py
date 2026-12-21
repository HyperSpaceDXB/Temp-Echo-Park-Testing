import urllib.request as u,urllib.error as e,os,json,sys
base='https://api.ngc.nvidia.com/v2/org/nvidia/team/maxine/resources/ar_sdk_core/versions'
class NoRedirect(u.HTTPRedirectHandler):
 def redirect_request(self,*a):return None
def get(url):
 req=u.Request(url,headers={'Authorization':'Bearer '+os.environ['NGC_CLI_API_KEY'],'Accept':'application/json'})
 try:r=u.build_opener(NoRedirect).open(req,timeout=60)
 except e.HTTPError as err:r=err
 except Exception as err:sys.exit(type(err).__name__)
 print(r.status,url,flush=True)
 if r.status not in (200,302,307):sys.exit(1)
 return r
import pathlib,shutil,hashlib,base64,zipfile
folder=pathlib.Path(__file__).resolve().parent/'third_party'
folder.mkdir(parents=True,exist_ok=True)
def download(base,version):
 url=base+'/'+version+'/files'
 for f in json.load(get(url))['recipeFiles']:
  name=f['path']
  assert pathlib.Path(name).name==name
  path=folder/name
  if not path.is_file() or path.stat().st_size!=f['sizeInBytes']:
   r=get(url+'/'+name)
   if r.headers.get('Location'):
    loc=r.headers['Location']
    assert loc.startswith("https://")
    try:r=u.urlopen(loc,timeout=120)
    except e.HTTPError as exc:sys.exit(str(exc.code)+' '+loc.split('?')[0])
    except Exception as exc:sys.exit(type(exc).__name__)
   with path.open('wb') as out:shutil.copyfileobj(r,out,1024*1024)
  print(name,path.stat().st_size,flush=True)
  assert path.stat().st_size==f['sizeInBytes']
  with path.open('rb') as z: assert hashlib.file_digest(z,'sha256').digest()==base64.b64decode(f['sha256_base64'])
  print("SHA256 OK",flush=True)
  if name.endswith('.zip'):
   with zipfile.ZipFile(path) as z:
    print(z.namelist()[:6],flush=True)
    assert all((folder/t).resolve().is_relative_to(folder.resolve()) for t in z.namelist())
    z.extractall(folder)

features=['nvarbodydetection','nvar3dbodyposeestimation','nvarbodyposeestimation']
models='https://api.ngc.nvidia.com/v2/org/nvidia/team/maxine/models/'

def install():
 for f,ver in zip(features,['1.2.1.0','1.2.1.0','1.2.0.1']):
  for suffix in ('lib_windows','models_windows_sm100'):
   url=models+f+'/'+ver+'_'+suffix+'/files'
   data=json.load(get(url))
   for name,loc,digest in zip(data['filepath'],data['urls'],data['sha256_base64'],strict=True):
    assert pathlib.Path(name).name==name and name not in ('.','..')
    host=u.urlparse(loc).hostname
    assert loc.startswith('https://') and host.endswith('.ngc.nvidia.com')
    lib=suffix=='lib_windows'
    dest=folder/f if lib else folder/'ARSDK/bin/models'
    dest.mkdir(parents=True,exist_ok=True)
    path=dest/name
    print(f,name,flush=True)
    def valid():
     if not path.is_file():return False
     with path.open('rb') as z:return hashlib.file_digest(z,'sha256').digest()==base64.b64decode(digest)
    if not valid():
     try:
      with u.urlopen(loc,timeout=150) as r,path.open('wb') as out:shutil.copyfileobj(r,out,1024*1024)
     except e.HTTPError as exc:sys.exit(str(exc.code)+' '+loc.split('?')[0])
     except Exception as exc:sys.exit(type(exc).__name__)
    assert valid(),name
    print('SHA256 OK',path.stat().st_size,flush=True)
    if lib:
     target=folder/'ARSDK/features'
     with zipfile.ZipFile(path) as z:
      assert all((target/t).resolve().is_relative_to(target.resolve()) for t in z.namelist())
      z.extractall(target)
if __name__=='__main__':
 key=os.environ.get('NGC_CLI_API_KEY','')
 if not key or ' ' in key or 'powershell' in key.lower():sys.exit('Missing or malformed environment value')
 download(base,'1.2.1.0_windows')
 install()
