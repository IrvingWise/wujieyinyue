# -*- coding: utf-8 -*-
"""从三张登记表生成 in3（阴三儿）艺人页 / 《未知艺术家》专辑页 / 11 首播放页。
顺序：艺人 → 专辑 → 歌曲。全部遵守项目约定（白字/折叠/头像/标题/播放栏/logo/命名）。"""
import io, os, re, json, html

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = 'https://aka.doubaocdn.com/s/'

data = json.loads(io.open('/tmp/in3_data.json', encoding='utf-8').read())
artist, album, songs = data['artist'], data['album'], data['songs']

ARTIST_NAME = 'in3（阴三儿）'          # 表格填的全名
ARTIST_FILE = 'in3.html'              # 英文名原名
ARTIST_IMG = 'assets/in3.webp'
ALBUM_NAME = album['name']            # 未知艺术家
ALBUM_FILE = 'weizhiyishujia.html'    # 中文拼音直拼
ALBUM_IMG = 'assets/weizhiyishujia.webp'
ALBUM_YEAR = '2008'                   # 表格年份列空，简介明确 2008 年发行
ALBUM_ARTIST = 'in3'                  # 表格「艺人」列填 in3

# 歌曲页文件名：中文拼音直拼 / 英文原名
SONG_FILES = {
    'Intro': 'intro.html',
    '黑': 'hei.html',
    '自由式': 'ziyoushi.html',
    '老师你好': 'laoshinihao.html',
    '我不管': 'wobuguan.html',
    '没钱没朋友': 'meiqianmeipengyou.html',
    '我又没说你': 'woyoumeishuoni.html',
    '北京晚报': 'beijingwanbao.html',
    '凭什么我买单': 'pingshenmawomaidan.html',
    '北京欢迎你回来': 'beijinghuanyingnihuilai.html',
    '实况': 'shikuang.html',
}


def esc(s):
    return html.escape(str(s), quote=True)


def build_artist():
    s = io.open(os.path.join(W, 'youkelilin.html'), encoding='utf-8').read()
    # 背景/头像
    s = s.replace("background-image:url('assets/youkelilin.jpg')",
                  "background-image:url('%s')" % ARTIST_IMG)
    s = s.replace('<img src="assets/youkelilin.jpg" alt="优客李林">',
                  '<img src="%s" alt="%s">' % (ARTIST_IMG, esc(ARTIST_NAME)))
    # 标题
    s = s.replace('<div class="hero-title" id="artistTitle">优客李林</div>',
                  '<div class="hero-title" id="artistTitle">%s</div>' % esc(ARTIST_NAME))
    # 认证：表格留空 → 清空内容，脚本会自动隐藏整块
    s = re.sub(r'(<span id="artistVerify">).*?(</span>)', r'\1\2', s)
    # 简介
    bio = artist['bio'].replace('\n', '\n')
    s = re.sub(r'(<div class="bio-text" id="bioText"[^>]*>).*?(</div>)',
               lambda m: m.group(1) + bio + m.group(2), s, count=1, flags=re.S)
    # 专辑数组：只放《未知艺术家》
    new_albums = "  var ALBUMS=[\n    {id:201, title:'%s', sub:'专辑 · %s', photo:'%s', page:'%s'}\n  ];" % (
        esc(ALBUM_NAME), ALBUM_YEAR, ALBUM_IMG, ALBUM_FILE)
    s = re.sub(r'  var ALBUMS=\[.*?\n  \];', new_albums, s, count=1, flags=re.S)
    s = s.replace('<title>优客李林 · 无界音乐</title>', '<title>%s · 无界音乐</title>' % esc(ARTIST_NAME))
    io.open(os.path.join(W, ARTIST_FILE), 'w', encoding='utf-8', newline='').write(s)
    print('ARTIST ->', ARTIST_FILE, len(s))


def build_album():
    s = io.open(os.path.join(W, 'rencuo.html'), encoding='utf-8').read()
    # 简介
    bio = album['bio']
    s = re.sub(r'(<div class="bio-text">).*?(</div>)',
               lambda m: m.group(1) + bio + m.group(2), s, count=1, flags=re.S)
    # 封面跟随标题
    s = re.sub(r'(<div class="hat-name">).*?(</div>)',
               lambda m: m.group(1) + esc(ALBUM_NAME) + m.group(2), s, count=1)
    s = re.sub(r'(<div class="hat-meta">).*?(</div>)',
               lambda m: m.group(1) + '%s · %s' % (ALBUM_YEAR, ALBUM_ARTIST) + m.group(2), s, count=1)
    # DATA
    new_data = ("const DATA = {\n"
                "  feature: { id:101, photo:'%s', title:'%s', artist:'%s' },\n"
                "  single:  { id:0,   photo:'%s', title:'%s', artist:'%s' }\n"
                "};" % (ALBUM_IMG, esc(ALBUM_NAME), ALBUM_ARTIST, ALBUM_IMG, esc(ALBUM_NAME), ALBUM_ARTIST))
    s = re.sub(r'const DATA = \{.*?\n\};', new_data, s, count=1, flags=re.S)
    # 曲目列表
    lines = []
    for song in songs:
        lines.append("  {name:%s, artist:%s, photo:'%s', dur:'--:--', href:%s}" % (
            json.dumps(song['name'], ensure_ascii=False),
            json.dumps(ARTIST_NAME, ensure_ascii=False), ALBUM_IMG,
            json.dumps(SONG_FILES[song['name']])))
    s = re.sub(r'var DEMO_TRACKS=\[.*?\n\];',
               'var DEMO_TRACKS=[\n' + ',\n'.join(lines) + '\n];', s, count=1, flags=re.S)
    # 署名/统计
    s = s.replace("document.getElementById('detailOwner').textContent='优客李林';",
                  "document.getElementById('detailOwner').textContent=%s;" % json.dumps(ARTIST_NAME, ensure_ascii=False))
    s = s.replace("document.getElementById('detailStats').textContent='专辑 · 1991';",
                  "document.getElementById('detailStats').textContent='专辑 · %s';" % ALBUM_YEAR)
    s = s.replace('<span id="detailOwner">优客李林</span>',
                  '<span id="detailOwner">%s</span>' % esc(ARTIST_NAME))
    # 标题
    s = s.replace('<title>认错 · 无界音乐</title>', '<title>%s · 无界音乐</title>' % esc(ALBUM_NAME))
    io.open(os.path.join(W, ALBUM_FILE), 'w', encoding='utf-8', newline='').write(s)
    print('ALBUM  ->', ALBUM_FILE, len(s))


def build_songs():
    # 以 build_songs.py 生成的样板（justforyou.html）为模板，它已含 logo/胶囊/切歌/保存脚本
    tpl = io.open(os.path.join(W, 'justforyou.html'), encoding='utf-8').read()
    album_js = json.dumps([{'name': x['name'], 'file': SONG_FILES[x['name']]} for x in songs],
                          ensure_ascii=False, separators=(',', ':'))
    for idx, song in enumerate(songs):
        name = song['name']
        data_js = ("const DATA = { single: { id:18, photo:'%s', title:%s, artist:%s, audio:%s } };\n"
                   "var ALBUM_SONGS=%s;\nvar CUR_INDEX=%d;" % (
                       ALBUM_IMG, json.dumps(name, ensure_ascii=False),
                       json.dumps(ARTIST_NAME, ensure_ascii=False),
                       json.dumps(song['audio'], ensure_ascii=False), album_js, idx))
        out = tpl
        out = re.sub(r'<title>.*?</title>', '<title>%s · 无界音乐</title>' % esc(name), out, count=1)
        out = re.sub(r'(id="singleDetailTitle">)[^<]*(</div>)',
                     lambda m: m.group(1) + esc(name) + m.group(2), out, count=1)
        out = re.sub(r'(id="singleDetailArtist">).*?(</div>)',
                     lambda m: m.group(1) + esc(ARTIST_NAME) + m.group(2), out, count=1)
        out = re.sub(r'(<audio[^>]*\s)src="[^"]*"', r'\1src="%s"' % esc(song['audio']), out, count=1)
        out = re.sub(r'var LYRICS=\[.*?\];', "var LYRICS=[{'t':0,'s':'暂无歌词，随心聆听'}];".replace("'", '"'),
                     out, count=1, flags=re.S)
        out = re.sub(r'const DATA = \{.*?\};\s*var ALBUM_SONGS=.*?;\s*var CUR_INDEX=\d+;',
                     data_js, out, count=1, flags=re.S)
        out = out.replace("goBack('rencuo.html')", "goBack('%s')" % ALBUM_FILE)
        fn = SONG_FILES[name]
        io.open(os.path.join(W, fn), 'w', encoding='utf-8', newline='').write(out)
        print('SONG   ->', fn, len(out))


if __name__ == '__main__':
    build_artist()
    build_album()
    build_songs()
