# -*- coding: utf-8 -*-
"""首页持久化播放器改造：滑出播放条 + 滑起播放页 + 切歌 + 封面主色。"""
import io, os, shutil

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(W, 'index.html')

CSS = r'''
/* ===== 持久化播放器（首页） ===== */
.player{
  background:var(--player-bg,linear-gradient(90deg,#4a1f1f,#2a1414)) !important;
  border-color:var(--player-border,#5a2a2a) !important;
  transform:translateY(140%);
  opacity:0;
  transition:transform .5s cubic-bezier(.22,.7,.3,1),opacity .4s ease,background .5s ease;
  will-change:transform,opacity;
}
.player.showing{transform:translateY(0);opacity:1}
.player .ph{overflow:hidden;background:#111}
.player .ph img{width:100%;height:100%;object-fit:cover;display:block}
.player .meta{cursor:pointer;padding:4px 6px;border-radius:8px}
.player .meta:hover{background:rgba(255,255,255,.12)}
.player .meta .n,.player .meta .a{color:#fff !important}
.player .ctrl button.play-big{background:#fff !important}
.player .ctrl button.play-big svg{fill:#000 !important}
.player .ctrl button.prev-song svg,.player .ctrl button.next-song svg{fill:#fff !important}

.play-overlay{
  position:fixed;inset:0;z-index:95;background:#000;overflow-y:auto;
  transform:translateY(100%);visibility:hidden;
  transition:transform .48s cubic-bezier(.22,.7,.3,1),visibility .48s;
  scrollbar-width:none;
}
.play-overlay::-webkit-scrollbar{display:none}
.play-overlay.open{transform:translateY(0);visibility:visible}
.play-overlay .po-bg{
  position:absolute;left:0;right:0;top:0;height:70vh;
  background-size:cover;background-position:center;filter:blur(48px);
  transform:scale(1.15);opacity:.55;pointer-events:none;
}
.play-overlay .po-shade{
  position:absolute;inset:0;pointer-events:none;
  background:linear-gradient(180deg,rgba(0,0,0,.35) 0%,rgba(0,0,0,.1) 28%,rgba(0,0,0,.75) 68%,#000 100%);
}
.play-overlay .po-back{
  position:absolute;left:18px;top:18px;z-index:4;width:38px;height:38px;
  border:none;border-radius:50%;background:rgba(0,0,0,.55);color:#fff;
  font-size:28px;line-height:36px;cursor:pointer;
}
.play-overlay .po-scroll{position:relative;z-index:2;padding:9vh 24px 60px;text-align:center}
.play-overlay .po-cover{
  width:min(46vh,42vw);max-width:340px;aspect-ratio:1;margin:0 auto;
  border-radius:10px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.65);
}
.play-overlay .po-cover img{width:100%;height:100%;object-fit:cover;display:block}
.play-overlay .po-cover .ph{width:100%;height:100%;border-radius:10px}
.play-overlay .po-title{font-size:30px;font-weight:900;color:#fff !important;margin-top:30px;line-height:1.2}
.play-overlay .po-artist{font-size:15px;color:#fff !important;margin-top:8px}
.play-overlay .po-ctrl{display:flex;align-items:center;justify-content:center;gap:34px;margin:26px 0 10px}
.play-overlay .po-ctrl button{background:none;border:none;color:#fff;cursor:pointer;display:flex;align-items:center;justify-content:center}
.play-overlay .po-ctrl svg{width:26px;height:26px;fill:#fff}
.play-overlay .po-ctrl .po-play{width:64px;height:64px;border-radius:50%;background:#fff}
.play-overlay .po-ctrl .po-play svg{width:26px;height:26px;fill:#000;margin-left:3px}
.play-overlay .po-progress{display:flex;align-items:center;gap:12px;color:#fff;font-size:12px;max-width:520px;margin:8px auto 0}
.play-overlay .po-bar{flex:1;height:4px;background:rgba(255,255,255,.28);border-radius:4px;position:relative;cursor:pointer}
.play-overlay .po-fill{position:absolute;left:0;top:0;bottom:0;width:0%;background:#fff;border-radius:4px}
'''

HTML = r'''
<div class="play-overlay" id="playOverlay">
  <div class="po-bg" id="poBg"></div>
  <div class="po-shade"></div>
  <button class="po-back" id="poBack" title="收起播放页">&#8249;</button>
  <div class="po-scroll">
    <div class="po-cover" id="poCover"></div>
    <div class="po-title" id="poTitle"></div>
    <div class="po-artist" id="poArtist"></div>
    <div class="po-ctrl">
      <button id="poPrev" title="上一首"><svg viewBox="0 0 24 24"><path d="M6 5h2v14H6zM20 5v14l-11-7z"/></svg></button>
      <button class="po-play" id="poPlay" title="播放/暂停"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></button>
      <button id="poNext" title="下一首"><svg viewBox="0 0 24 24"><path d="M16 5h2v14h-2zM4 5l11 7-11 7z"/></svg></button>
    </div>
    <div class="po-progress"><span id="poCur">0:00</span><div class="po-bar" id="poBar"><div class="po-fill" id="poFill"></div></div><span id="poDur">0:00</span></div>
  </div>
</div>
<audio id="globalAudio" preload="metadata"></audio>
'''

JS = r'''
<script>
/* ===== 持久化播放器：返回不暂停 + 播放条滑出 + 播放页滑起 + 切歌 ===== */
(function(){
  var D = 'https://aka.doubaocdn.com/s/';
  var TRACKS = [
    {name:'心动一半', artist:'汤令山 Gareth.T', cover:DATA.single.photo, audio:DATA.single.audio},
    {name:'认错', artist:'优客李林', cover:'assets/rencuo.webp', audio:D+'LxU3R28TRz'},
    {name:'Just For You', artist:'优客李林', cover:'assets/rencuo.webp', audio:D+'EkM2gYl6VJ'},
    {name:'谁能了解谁的寂寞', artist:'优客李林', cover:'assets/rencuo.webp', audio:D+'c2UUEIU8RW'},
    {name:'说不的心情', artist:'优客李林', cover:'assets/rencuo.webp', audio:D+'PZfqTySh0l'},
    {name:'Dream On', artist:'优客李林', cover:'assets/rencuo.webp', audio:D+'QXmV5IalYB'},
    {name:'你的愁、我的梦', artist:'优客李林', cover:'assets/rencuo.webp', audio:D+'AkWBlEUp4s'},
    {name:'Take It On The Run', artist:'优客李林', cover:'assets/rencuo.webp', audio:D+'VfSVArSjUs'},
    {name:'这一次我的名字叫做孤独', artist:'优客李林', cover:'assets/rencuo.webp', audio:D+'T2VOluhCjP'},
    {name:'祝福的歌', artist:'优客李林', cover:'assets/rencuo.webp', audio:D+'KXmgCqf49C'},
    {name:'逞强的假面', artist:'优客李林', cover:'assets/rencuo.webp', audio:D+'BWwzUiURNC'}
  ];
  var KEY = 'wujie_player';
  var audio = document.getElementById('globalAudio');
  var player = document.querySelector('.player');
  var overlay = document.getElementById('playOverlay');
  var idx = -1;
  var returnView = 'home';
  var colorFor = {};

  function $(id){ return document.getElementById(id); }
  function fmt(t){
    if(!isFinite(t)||t<0) t=0;
    return Math.floor(t/60)+':'+(Math.floor(t%60)<10?'0':'')+Math.floor(t%60);
  }
  function coverHTML(t){
    var src = t.cover || '';
    return src && src.trim()
      ? '<div class="ph has-photo"><img src="'+src+'" alt="'+t.name+'"></div>'
      : '<div class="ph"><span class="num">17</span></div>';
  }
  /* 封面主色：优先用预置色（file:// 下 canvas 会被跨域限制），否则 canvas 取色 */
  var KNOWN = {
    'assets/rencuo.webp': [96,64,64]          // 《认错》封面暖褐主色（实测）
  };
  function makeColor(p){
    var m=0.68;  // 压暗但保留封面的色彩倾向，保证全站白字可读
    var rgb=[Math.round(p[0]*m),Math.round(p[1]*m),Math.round(p[2]*m)];
    var bright=[Math.min(255,rgb[0]+24),Math.min(255,rgb[1]+24),Math.min(255,rgb[2]+24)];
    return {bg:'linear-gradient(90deg,rgb('+rgb.join(',')+'),rgb('+bright.join(',')+'))',
            border:'rgba(255,255,255,.28)',
            solid:'rgb('+rgb.join(',')+')'};
  }
  function fallbackFor(src){
    if(KNOWN[src]) return KNOWN[src];
    if(src && src.indexOf('data:image/')===0) return [150,168,190];  // 心动一半：雪地蓝白封面
    return [96,64,64];
  }
  function dominantColor(src, cb){
    if(colorFor[src]){ cb(colorFor[src]); return; }
    var fallback = makeColor(fallbackFor(src));
    var img = new Image();
    img.onload = function(){
      try{
        var c = document.createElement('canvas');
        c.width = c.height = 24;
        var ctx = c.getContext('2d');
        ctx.drawImage(img,0,0,24,24);
        var d = ctx.getImageData(0,0,24,24).data;
        var buckets = {};
        for(var i=0;i<d.length;i+=4){
          if(d[i+3]<128) continue;
          var mx=Math.max(d[i],d[i+1],d[i+2]), mn=Math.min(d[i],d[i+1],d[i+2]);
          if(mx>242 || mn<18 || mx-mn<18) continue;   // 排除纯白/纯黑/灰
          var k=Math.round(d[i]/32)*32+','+Math.round(d[i+1]/32)*32+','+Math.round(d[i+2]/32)*32;
          buckets[k]=(buckets[k]||0)+1;
        }
        var best='', n=0;
        for(var k in buckets){ if(buckets[k]>n){ n=buckets[k]; best=k; } }
        var res = best ? makeColor(best.split(',').map(Number)) : fallback;
        colorFor[src]=res; cb(res);
      }catch(e){ colorFor[src]=fallback; cb(fallback); }
    };
    img.onerror = function(){ colorFor[src]=fallback; cb(fallback); };
    img.src = src;
  }
  function applyColor(t){
    if(!t || !t.cover){ return; }
    $('poBg').style.backgroundImage = 'url("'+t.cover+'")';
    dominantColor(t.cover, function(c){
      if(!c) return;
      player.style.setProperty('--player-bg', c.bg);
      player.style.setProperty('--player-border', c.border);
      $('poBg').style.backgroundColor = c.solid;
    });
  }
  function syncMini(){
    var t = TRACKS[idx];
    if(!t) return;
    $('playerCover').innerHTML = coverHTML(t);
    $('playerName').textContent = t.name;
    $('playerArtist').textContent = t.artist;
    player.classList.add('showing');
    applyColor(t);
  }
  function syncOverlay(){
    var t = TRACKS[idx];
    if(!t) return;
    $('poCover').innerHTML = coverHTML(t);
    $('poTitle').textContent = t.name;
    $('poArtist').textContent = t.artist;
    applyColor(t);
    syncPlayIcon();
  }
  function syncPlayIcon(){
    var path = audio.paused ? 'M8 5v14l11-7z' : 'M6 5h4v14H6zM14 5h4v14h-4z';
    $('poPlay').innerHTML = '<svg viewBox="0 0 24 24"><path d="'+path+'"/></svg>';
    var mini = document.querySelector('.player .play-big');
    if(mini) mini.innerHTML = '<svg viewBox="0 0 24 24"><path d="'+path+'"/></svg>';
  }
  function save(){
    if(idx<0) return;
    try{ sessionStorage.setItem(KEY, JSON.stringify({audio:TRACKS[idx].audio, t:audio.currentTime, paused:audio.paused})); }catch(e){}
  }
  function play(i, start){
    if(i<0||i>=TRACKS.length) return;
    idx = i;
    var t = TRACKS[i];
    audio.src = t.audio;
    if(start && isFinite(start)){
      try{ audio.currentTime = start; }catch(e){}
    }
    var pr = audio.play();
    if(pr && pr.catch) pr.catch(function(){});
    syncMini(); syncOverlay();
    save();
  }
  function next(){ play((idx+1+TRACKS.length)%TRACKS.length); }
  function prev(){ play((idx-1+TRACKS.length)%TRACKS.length); }
  function openOverlay(view){
    if(idx<0) play(0);
    returnView = view || returnView;
    overlay.classList.add('open');
    syncOverlay();
  }
  function closeOverlay(){
    overlay.classList.remove('open');
    save();
    returnView = 'home';   // 首页本身就是承载页，滑下后回到滑起前的首页视图
  }

  /* 迷你播放条：点名字/封面滑起播放页 */
  document.querySelector('.player .meta').addEventListener('click', function(){ openOverlay(); });
  $('playerCover').addEventListener('click', function(){ openOverlay(); });
  /* 迷你播放条：播放/暂停、上一首、下一首 */
  var ctrl = document.querySelector('.player .ctrl');
  var like = ctrl.querySelector('button');
  var prevBtn = document.createElement('button');
  prevBtn.className = 'prev-song';
  prevBtn.title = '上一首';
  prevBtn.innerHTML = '<svg viewBox="0 0 24 24"><path d="M6 5h2v14H6zM20 5v14l-11-7z"/></svg>';
  ctrl.insertBefore(prevBtn, like);
  ctrl.addEventListener('click', function(e){
    var b = e.target.closest('button');
    if(!b) return;
    if(b.classList.contains('play-big')){
      if(idx<0){ play(0); return; }
      if(audio.paused){ var p=audio.play(); if(p&&p.catch) p.catch(function(){}); }
      else audio.pause();
      syncPlayIcon(); save();
    } else if(b.classList.contains('prev-song')){
      prev();
    } else if(b.getAttribute('title')==='下一首'){
      next();
    }
  });

  /* 播放页按钮 */
  $('poBack').addEventListener('click', closeOverlay);
  $('poPrev').addEventListener('click', prev);
  $('poNext').addEventListener('click', next);
  $('poPlay').addEventListener('click', function(){
    if(audio.paused){ var p=audio.play(); if(p&&p.catch) p.catch(function(){}); }
    else audio.pause();
    syncPlayIcon(); save();
  });
  $('poBar').addEventListener('click', function(e){
    if(!isFinite(audio.duration)) return;
    var r=this.getBoundingClientRect();
    audio.currentTime = Math.max(0,Math.min(1,(e.clientX-r.left)/r.width))*audio.duration;
  });

  audio.addEventListener('timeupdate', function(){
    var p = isFinite(audio.duration) ? (audio.currentTime/audio.duration*100) : 0;
    $('poFill').style.width = p+'%';
    $('poCur').textContent = fmt(audio.currentTime);
    $('poDur').textContent = fmt(audio.duration);
  });
  audio.addEventListener('play', syncPlayIcon);
  audio.addEventListener('pause', syncPlayIcon);
  audio.addEventListener('ended', next);
  window.addEventListener('beforeunload', save);

  /* 「心动一半」播放按钮：不再跳出页面，直接在本页滑起播放页持续播放 */
  var splay = document.querySelector('#singleCard .splay');
  if(splay){
    splay.addEventListener('click', function(e){
      e.stopImmediatePropagation();
      e.preventDefault();
      play(0); openOverlay();
    }, true);
  }

  /* 恢复上次播放：从其他页面返回时继续播放并滑出播放条 */
  var st = null;
  try{ st = JSON.parse(sessionStorage.getItem(KEY)||'null'); }catch(e){}
  if(st && st.audio){
    var found = -1;
    for(var i=0;i<TRACKS.length;i++){ if(TRACKS[i].audio===st.audio){ found=i; break; } }
    if(found>=0){
      idx = found;
      try{ audio.src = TRACKS[found].audio; if(st.t) audio.currentTime = st.t; }catch(e){}
      var pr2 = audio.play();
      if(pr2 && pr2.catch) pr2.catch(function(){});
      syncMini(); syncOverlay();
    }
  }
})();
</script>
'''


def main():
    s = io.open(P, encoding='utf-8').read()
    assert s.count('</style>') >= 1
    assert s.count('</body>') == 1
    # CSS 插到最后一个 </style> 前
    pos = s.rfind('</style>')
    s = s[:pos] + CSS + '\n' + s[pos:]
    # HTML + JS 插到 </body> 前
    s = s.replace('</body>', HTML + '\n' + JS + '\n</body>', 1)
    io.open(P, 'w', encoding='utf-8', newline='').write(s)
    shutil.copyfile(P, os.path.join(W, 'index_v2.html'))
    print('patched index.html + index_v2.html, size', len(s))


if __name__ == '__main__':
    main()
