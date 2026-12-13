# -*- coding: utf-8 -*-
"""按「心动一半」(single.html) 样板生成歌曲播放页，并灌入 LRC 动态歌词。"""
import re, io, os, json, html

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LRC = 'D:/HuaweiMoveData/Users/opr74/Desktop/曲库/in3/'

D = 'https://aka.doubaocdn.com/s/'

SONGS = [
    dict(name='认错', file='rencuo2.html', lrc='认错.txt', audio=D + 'LxU3R28TRz'),
    dict(name='Just For You', file='justforyou.html', lrc='just for you.txt', audio=D + 'EkM2gYl6VJ'),
    dict(name='谁能了解谁的寂寞', file='shuinengliaojiesheidejimo.html', lrc='谁能了解谁的寂寞.txt', audio=D + 'c2UUEIU8RW'),
    dict(name='说不的心情', file='shuobudexinqing.html', lrc='说不的心情.txt', audio=D + 'PZfqTySh0l'),
    dict(name='Dream On', file='dreamon.html', lrc=None, audio=D + 'QXmV5IalYB'),
    dict(name='你的愁、我的梦', file='nidechouwodedemeng.html', lrc=None, audio=D + 'AkWBlEUp4s'),
    dict(name='Take It On The Run', file='takeitotherun.html', lrc=None, audio=D + 'VfSVArSjUs'),
    dict(name='这一次我的名字叫做孤独', file='zheyiciwodemingzijiaozuogudu.html', lrc=None, audio=D + 'T2VOluhCjP'),
    dict(name='祝福的歌', file='zhufudege.html', lrc=None, audio=D + 'KXmgCqf49C'),
    dict(name='逞强的假面', file='chengqiangdejiamian.html', lrc=None, audio=D + 'BWwzUiURNC'),
]


# 音频文件名 slug（页面文件名 rencuo2.html 对应音频 rencuo.m4a）
SLUG = {'rencuo2': 'rencuo'}


def slug_of(song):
    base = song['file'][:-5]
    return SLUG.get(base, base)


def parse_lrc(path):
    raw = io.open(path, encoding='utf-8-sig', errors='replace').read()
    off = 0
    for line in raw.splitlines():
        m = re.match(r'^\s*\[offset\s*:\s*([+-]?\d+)\s*\]', line)
        if m:
            off = int(m.group(1))
            break
    out = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        if re.match(r'^\[(ti|ar|al|by|offset|length)\s*:', line):
            continue
        stamps = re.findall(r'\[(\d+):(\d+)(?:[.:](\d+))?\]', line)
        if not stamps:
            continue
        text = re.sub(r'\[[^\]]*\]', '', line).strip()
        text = text.replace('（站长的偶像）', '')
        if not text:
            continue
        for mm, ss, ms in stamps:
            t = int(mm) * 60 + int(ss)
            if ms:
                t += int(ms) / (10 ** len(ms))
            if off:
                t = max(0.0, t - off / 1000.0)
            out.append((round(t, 2), text))
    res, seen = [], set()
    for t, s in sorted(out, key=lambda x: x[0]):
        if (t, s) in seen:
            continue
        seen.add((t, s))
        res.append({'t': t, 's': s})
    return res


def build_template():
    tpl = io.open(os.path.join(W, 'single.html'), encoding='utf-8').read()
    tpl = re.sub(r'<script[^>]*src="/page/page_comm/inject\.js"[^>]*></script>\s*', '', tpl)
    tpl = re.sub(r'\s+data-page-node-id="[^"]*"', '', tpl)
    tpl = re.sub(r'\s+data-pnid-children="[^"]*"', '', tpl)
    tpl = re.sub(r'<!--pnid:[^>]*?-->', '', tpl)
    blocks = list(re.finditer(r'<script[^>]*>.*?</script>', tpl, re.S))
    assert len(blocks) == 3, len(blocks)
    d = blocks[0]
    tpl = tpl[:d.start()] + '<script>\n/* ===== 歌曲数据（由歌曲登记表生成） ===== */\n__DATA__\n</script>' + tpl[d.end():]

    old_line = '.lyric-line{padding:7px 8px;font-size:15px;line-height:1.5;color:#fff;cursor:pointer;transition:color .3s,font-size .3s,transform .3s;transform-origin:left center}'
    assert tpl.count(old_line) == 1
    tpl = tpl.replace(old_line, old_line + '\n'
        '  .lyric-line{opacity:.38;transition:color .3s,opacity .3s,font-size .3s,transform .3s}\n'
        '  .lyric-line.sung{opacity:.6}\n'
        '  .lyric-line:hover{opacity:.85}\n'
        '  .lyric-line.active{opacity:1}')

    # 底部品牌区改用「无界音乐」官方 logo（assets/logo.png，白色线条透明底）
    tpl = tpl.replace(
        '<span class="mark"><svg viewBox="0 0 24 24"><path d="M9 18V5l12-2v13M9 9l12-2M6 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6zm12-2a3 3 0 1 0 0-6 3 3 0 0 0 0 6z"/></svg></span>',
        '<span class="mark"><img src="assets/logo.png" alt="无界音乐"></span>')
    tpl = tpl.replace(
        '.lyric-brand .mark{width:30px;height:30px;border:2px solid #fff;border-radius:50%;display:flex;align-items:center;justify-content:center}',
        '.lyric-brand .mark{width:61px;height:42px;display:flex;align-items:center;justify-content:center;flex-shrink:0}')
    tpl = tpl.replace(
        '.lyric-brand .mark svg{width:17px;height:17px;fill:#fff}',
        '.lyric-brand .mark svg{width:17px;height:17px;fill:#fff}\n'
        '  .lyric-brand .mark img{width:61px;height:42px;object-fit:contain;display:block}')

    # 音频缺失提示条
    anchor = '.single-lyrics{margin:34px auto 0;max-width:560px;text-align:left}'
    assert tpl.count(anchor) == 1
    tpl = tpl.replace(anchor,
        '.audio-hint{display:none;margin:12px 0 0;padding:9px 14px;border-radius:999px;'
        'background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.28);'
        'color:#fff !important;font-size:13px;line-height:1.6;max-width:560px}\n'
        '  ' + anchor)

    tpl = tpl.replace('<title>心动一半 · 无界音乐</title>', '<title>__NAME__ · 无界音乐</title>')
    tpl = tpl.replace('id="singleDetailTitle">心动一半</div>',
                      'id="singleDetailTitle">__NAME__</div>\n      <div class="audio-hint" id="audioHint"></div>')
    tpl = tpl.replace('id="singleDetailArtist">汤令山 Gareth.T</div>', 'id="singleDetailArtist">__ARTIST__</div>')
    tpl = tpl.replace('<button title="上一首">', '<button id="prevSong" title="上一首">')
    tpl = tpl.replace('<button title="下一首">', '<button id="nextSong" title="下一首">')
    tpl = tpl.replace('<button title="循环">', '<button id="loopSong" title="循环">')
    tpl = re.sub(r'(<audio[^>]*\s)src="[^"]*"', r'\1src="__AUDIO_HTML__"', tpl, count=1)
    tpl = re.sub(r'var LYRICS=\[.*?\];', 'var LYRICS=__LYRICS__;', tpl, count=1, flags=re.S)
    tpl = tpl.replace("goBack('detail.html?kind=single')", "goBack('rencuo.html')")
    tpl = tpl.replace('/* 页面入口：进入即打开播放页并自动播放 */\nopenSingle();', '__EXTRA__\n/* 页面入口：进入即打开播放页并自动播放 */\nopenSingle();')
    return tpl


def existing_lyrics(fname):
    """歌词 txt 不在时，复用已生成页面里解析好的 LYRICS，避免动态歌词丢失。"""
    p = os.path.join(W, fname)
    if not os.path.exists(p):
        return None
    s = io.open(p, encoding='utf-8').read()
    m = re.search(r'var LYRICS=(\[.*?\]);', s, re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
    except Exception:
        return None
    if len(data) <= 1 and data and data[0].get('s') == '暂无歌词，随心聆听':
        return None
    return data


EXTRA = r'''/* ===== 专辑内切歌（沿用「心动一半」同一套交互，补齐上一首/下一首/循环） ===== */
(function(){
  var prev=document.getElementById('prevSong'),
      next=document.getElementById('nextSong'),
      loop=document.getElementById('loopSong');
  function goSong(step){
    var n=ALBUM_SONGS.length;
    var i=(CUR_INDEX+step+n)%n;
    if(ALBUM_SONGS[i]) location.href=ALBUM_SONGS[i].file;
  }
  if(prev) prev.addEventListener('click',function(){goSong(-1);});
  if(next) next.addEventListener('click',function(){goSong(1);});
  if(loop) loop.addEventListener('click',function(){
    audioEl.loop=!audioEl.loop;
    loop.style.color=audioEl.loop?'#fa243c':'#fff';
  });
  /* 播放源：站内 assets/songs/<slug>.m4a；失效自动试 .mp3；都没有则提示补文件 */
  var a=document.getElementById('singleAudio');
  var hint=document.getElementById('audioHint');
  var triedMp3=false;
  function showHint(){
    if(!hint) return;
    var base=DATA.single.audio.split('/').pop().replace(/\.m4a$/,'');
    hint.textContent='音频暂时无法播放 —— 请把《'+DATA.single.title+'》的音频文件放到 assets/songs/ 目录，命名为 '+base+'.m4a 或 '+base+'.mp3。';
    hint.style.display='block';
  }
  if(a){
    if(DATA.single.audio) a.setAttribute('src', DATA.single.audio);
    a.addEventListener('error', function(){
      var cur=a.getAttribute('src')||'';
      if(!triedMp3 && /\.m4a$/i.test(cur)){
        triedMp3=true;
        a.setAttribute('src', cur.replace(/\.m4a$/i,'.mp3'));
        a.load();
        var pr=a.play(); if(pr&&pr.catch) pr.catch(function(){});
        return;
      }
      showHint();
    });
  }
})();'''


def main():
    tpl = build_template()
    album = [{'name': s['name'], 'file': s['file']} for s in SONGS]
    album_js = json.dumps(album, ensure_ascii=False, separators=(',', ':'))

    for idx, s in enumerate(SONGS):
        src = s['audio']
        lyrics = None
        if s['lrc']:
            lp = LRC + s['lrc']
            if os.path.exists(lp):
                lyrics = parse_lrc(lp)
            else:
                lyrics = existing_lyrics(s['file'])
        if not lyrics:
            lyrics = [{'t': 0, 's': '暂无歌词，随心聆听'}]
        single = {'id': 18, 'photo': 'assets/rencuo.webp', 'title': s['name'],
                  'artist': '优客李林', 'audio': src}
        data_js = 'const DATA = ' + json.dumps({'single': single}, ensure_ascii=False, separators=(',', ':')) + ';'
        data_js += '\nvar ALBUM_SONGS=' + album_js + ';'
        data_js += '\nvar CUR_INDEX=' + str(idx) + ';'

        out = tpl
        out = out.replace('__NAME__', html.escape(s['name'], quote=True))
        out = out.replace('__ARTIST__', '优客李林')
        out = out.replace('__AUDIO_HTML__', src)
        out = out.replace('__LYRICS__', json.dumps(lyrics, ensure_ascii=False, separators=(',', ':')))
        out = out.replace('__DATA__', data_js)
        out = out.replace('__EXTRA__', EXTRA)

        for ph in ('__NAME__', '__ARTIST__', '__AUDIO_HTML__', '__LYRICS__', '__DATA__', '__EXTRA__'):
            assert ph not in out, ph + ' left in ' + s['file']

        io.open(os.path.join(W, s['file']), 'w', encoding='utf-8', newline='').write(out)
        print('WRITE %-34s lyrics=%-3d size=%-6d audio=%s' % (s['file'], len(lyrics), len(out), src))

    stale = os.path.join(W, 'shuobuliaodexinqing.html')
    if os.path.exists(stale):
        os.remove(stale)
        print('REMOVE shuobuliaodexinqing.html (歌名修正为「说不的心情」)')


if __name__ == '__main__':
    main()
