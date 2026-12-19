"""Loopback-only publisher. Run from the Windows launcher."""
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import threading
import webbrowser

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PORT = 18761
ADDRESS = f'127.0.0.1:{PORT}'
SITE = 'https://fengxiaolong886.github.io/LittleArtMuseum/'
REMOTE = 'https://github.com/fengxiaolong886/LittleArtMuseum.git'
KEY = secrets.token_urlsafe()
LOCK = threading.Lock()
FIELDS = ('heading', 'body', 'tip', 'question')


class Notice(Exception):
    pass


def check(condition, message):
    if not condition:
        raise Notice(message)


def git(*args):
    run = subprocess.run(['git', '-c', 'http.version=HTTP/1.1', *args], cwd=ROOT,
                         env=dict(os.environ, GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='never'),
                         capture_output=True, timeout=100)
    check(run.returncode == 0, 'Git 操作未完成，请检查网络、GitHub 登录与仓库状态。')
    return run.stdout.decode('utf8').strip()


def read(name):
    return (ROOT/name).read_text(encoding='utf-8-sig')


def inventory():
    src = read('catalog.js')
    topics, data = src.split('const catalog=')
    themes = json.loads(topics.split('=', 1)[1].strip().rstrip(';'))
    items = json.loads(data.strip().rstrip(';'))
    reviews = json.loads(read('reviews.js').split('=', 1)[1].strip().rstrip(';'))
    next_id = str(1 + max(int(item[0]) for item in items)).zfill(3)
    return themes, items, reviews, next_id


def pending():
    p = ROOT/'.git/studio-pending.json'
    return json.loads(p.read_text()) if p.exists() else None


def info():
    themes, items, reviews, next_id = inventory()
    return dict(themes=themes, count=len(items), next=next_id,
                unrated=[row[:2] for row in items if row[0] not in reviews],
                pending=pending() is not None)


def safe(text, limit):
    private=ROOT/'.git/studio-local/private.txt'
    if private.exists() and isinstance(text,str):
        compact=re.sub(r'[^一-龥a-zA-Z0-9]','',text).lower()
        for term in private.read_text(encoding='utf-8-sig').splitlines():
            term=re.sub(r'[^一-龥a-zA-Z0-9]','',term).lower()
            check(not term or term not in compact,'文字含本机隐私关键词，请删除后再试。')
    check(isinstance(text, str) and 0 < len(text.strip()) <= limit, '文字为空或长度超限。')
    check(not re.search(r'[<>&@"\\/\x00-\x1f]|\d{7}|学校|小学|幼儿园|班级|学号|电话|住址|身份证', text),
          '请移除联系方式、学校、路径或特殊符号。')
    return text.strip()


def encode_images(url):
    check(isinstance(url, str) and url.startswith('data:image/png;base64,'), '请先选择图片。')
    with Image.open(BytesIO(base64.b64decode(url.split(',', 1)[1], validate=True)), formats=['PNG']) as image:
        check(max(image.size) <= 2400 and min(image.size) >= 32, '图片尺寸不合适。')
        rgba = image.convert('RGBA')
        check(rgba.getbbox(), '图片为空。')
        fresh = Image.new('RGBA', rgba.size)
        fresh.paste(rgba, mask=None)
        # Erase invisible RGB and never copy input metadata.
        fresh.paste((0,0,0,0), mask=rgba.getchannel('A').point(lambda a: 255 if a == 0 else 0))
        size = fresh.size
        output = []
        for max_size, quality in [(2400, 89), (650, 82)]:
            fresh.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            buf = BytesIO()
            fresh.save(buf, 'WEBP', quality=quality)
            output.append(buf.getvalue())
    return size, output


def prepare(d):
    themes, items, reviews, next_id = inventory()
    existing = d.get('existing')
    paths = {}
    if existing:
        check(existing in [r[0] for r in items] and existing not in reviews, '作品已更新，请刷新。')
        number = existing
    else:
        check(d.get('number') == next_id, '馆藏已变化，请刷新后重试。')
        number = next_id
        title = safe(d.get('title'), 40)
        topic = d.get('topic')
        check(type(topic) is int and 0 <= topic < len(themes), '请选择主题。')
        size, images = encode_images(d.get('image'))
        for folder, content in zip(('art','thumb'), images):
            name = f'{folder}/{number}.webp'
            check(not (ROOT/name).exists(), '编号冲突，未覆盖文件。')
            paths[name] = content
        row = [number, title, topic, *size]
        src = read('catalog.js').rstrip()
        check(src.endswith('];'), '馆藏格式已变化。')
        paths['catalog.js'] = (src[:-2] + ',\n' + json.dumps(row, ensure_ascii=False) + '];\n').encode()
    if existing or d.get('review'):
        review = d.get('review')
        check(isinstance(review, dict), '请填写赏析。')
        entry = {k: safe(review.get(k), n) for k,n in zip(FIELDS, (60,600,240,120))}
        scores = review.get('scores')
        check(isinstance(scores,list) and len(scores)==4 and all(type(v) is int and 0<=v<=25 for v in scores),
              '请填写四个 0 至 25 的整数。')
        entry['scores'] = scores
        reviews[number] = entry
        paths['reviews.js'] = ('const reviews = '+json.dumps(reviews, ensure_ascii=False, indent=2)+';\n').encode()
    return number, paths


def push():
    record = pending()
    check(record and git('rev-parse','HEAD') == record['commit'], '待发布记录与本地提交不一致。')
    try:
        git('push', 'origin', record['commit']+':refs/heads/main')
    except (Notice, subprocess.TimeoutExpired):
        raise Notice('已在本机提交，但未确认推送成功。请检查网络和 GitHub 登录，再点重试。')
    (ROOT/'.git/studio-pending.json').unlink()
    return dict(link=SITE+'#work/'+record['number'])


def publish(d):
    check(git('remote','get-url','--push','origin') == REMOTE and git('branch','--show-current')=='main',
          '请在原展馆项目的 main 分支运行。')
    if d.get('retry') is True:
        return push()
    check(not pending(), '还有待发布作品，请先重试。')
    check(d.get('confirmed') is True, '请先核对隐私信息。')
    number, paths = prepare(d)
    check(not git('status','--porcelain','--untracked-files=no'), '有未提交的项目修改，请先处理。')
    head = git('rev-parse','HEAD')
    check(git('ls-remote','origin','refs/heads/main').split()[0] == head, '本地与远端版本不一致，请先同步。')
    before = {ROOT/n: (ROOT/n).read_bytes() if (ROOT/n).exists() else None for n in paths}
    try:
        for name, content in paths.items():
            with (ROOT/name).open('wb' if name.endswith('.js') else 'xb') as f:
                f.write(content)
        git('add','--',*paths)
        git('commit','--only','-m','Update exhibit '+number,'--',*paths)
    except Exception:
        if git('rev-parse','HEAD') == head:
            staged = [n for n in paths if git('ls-files','--',n)]
            if staged:
                git('restore','--staged','--',*staged)
            for file, data in before.items():
                if data is None:
                    file.unlink(missing_ok=True)
                else:
                    file.write_bytes(data)
        raise
    record = dict(commit=git('rev-parse','HEAD'),number=number)
    (ROOT/'.git/studio-pending.json').write_text(json.dumps(record))
    return push()


def duplicate(im):
    from PIL import ImageChops, ImageStat
    def fingerprint(pic):
        small=pic.convert('RGBA').resize((48,48),Image.Resampling.BOX)
        rgb=Image.new('RGB',small.size,'white')
        rgb.paste(small,mask=small.getchannel('A'))
        return rgb
    source=fingerprint(im)
    for n,title,topic,w,h in inventory()[1]:
        thumb=ROOT/'thumb'/(n+'.webp')
        if abs(w*im.height/(h*im.width)-1)>.01 or not thumb.exists():
            continue
        with Image.open(thumb) as other:
            diff=ImageChops.difference(source,fingerprint(other))
            if max(ImageStat.Stat(diff).mean)<3.8:
                return {'number':n,'title':title}
    return None


def assist(path,d):
    import draft
    try:
        import photo
    except ImportError:
        raise Notice('本地识别组件不可用，请检查 Python 环境。未发送图片。')
    if path=='/scan':
        try:
            out=photo.process(d['image'],d.get('enhance') is True)
            out['duplicate']=duplicate(photo.canvas(d['image']))
            return out
        except Exception:
            raise Notice('本机扫描未完成，请检查图片和识别组件。请手动遮挡隐私，未发送图片。')
    if path=='/repair':
        try:
            return photo.repair(d['image'],d['regions'])
        except ValueError:
            raise Notice('遮挡面积太大或没有有效选区。请调整选区或保留实色遮挡。')
    check(d.get('checked') is True,'请检查公开预览后再生成。')
    themes,items,reviews,_=inventory()
    if d.get('existing'):
        n=d['existing']
        check(n in [row[0] for row in items] and n not in reviews,'作品信息已变，请刷新。')
        with Image.open(ROOT/'art'/(n+'.webp')) as im:
            image=im.convert('RGBA')
    else:
        image=photo.canvas(d['image'])
    def validate(r):
        check(isinstance(r,dict) and type(r.get('topic')) is int and 0<=r['topic']<len(themes),'AI 分类无效。')
        for k,limit in zip(['title',*FIELDS],(40,60,600,240,120)):
            safe(r.get(k),limit)
        scores=r.get('scores')
        check(isinstance(scores,list) and len(scores)==4 and all(type(x) is int and 0<=x<=25 for x in scores),'AI 分数无效。')
    try:
        return draft.generate(image,themes,ROOT/'.git/studio-local/drafts',validate)
    except draft.DraftError as e:
        raise Notice(str(e))


class Handler(BaseHTTPRequestHandler):
    def send(self, data, mime='application/json', status=200):
        body = data if isinstance(data,bytes) else (data if isinstance(data,str) else json.dumps(data)).encode()
        self.send_response(status)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' blob: data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get('Host') == ADDRESS and re.fullmatch(r'/art/[0-9]{3,8}[.]webp',self.path):
            image = ROOT/self.path[1:]
            if image.is_file():
                return self.send(image.read_bytes(),'image/webp')
        if self.headers.get('Host') != ADDRESS or self.path != '/':
            return self.send({},status=404)
        self.send(read('studio/page.tpl').replace('STUDIO_KEY', KEY),'text/html')

    def do_POST(self):
        if (self.headers.get('Host') != ADDRESS or self.headers.get('Origin') != 'http://'+ADDRESS
                or self.headers.get('X-Studio') != KEY or self.path not in ['/info','/publish','/scan','/draft','/repair']):
            return self.send({},status=403)
        try:
            n = int(self.headers['Content-Length'])
            check(0<n<36000000,'数据过大。')
            self.connection.settimeout(30)
            data = json.loads(self.rfile.read(n))
            with LOCK:
                if self.path=='/info':
                    result=info()
                elif self.path=='/publish':
                    result=publish(data)
                else:
                    result=assist(self.path,data)
            self.send(result)
        except Notice as err:
            self.send(dict(error=str(err),pending=bool(pending())),status=400)
        except Exception:
            self.send(dict(error='操作未完成，请检查文件格式、网络和项目状态。',pending=bool(pending())),status=400)


if __name__=='__main__':
    try:
        server = ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
    except OSError:
        from http.client import HTTPConnection
        conn = HTTPConnection('127.0.0.1',PORT,timeout=2)
        conn.request('GET','/')
        if 'Little Art Museum Studio' in conn.getresponse().read(2048).decode('utf8','ignore'):
            webbrowser.open('http://'+ADDRESS+'/')
            raise SystemExit(0)
        raise
    webbrowser.open('http://'+ADDRESS+'/')
    print('Little Art Museum  http://'+ADDRESS+'/   Ctrl+C to stop')
    server.serve_forever()

