/* 无界音乐 · 通用持久化播放栏
 * 任意页面引入本脚本后：从播放页返回时继续播放、播放栏从底部滑出、
 * 点歌名/封面重新滑起播放页、上一首/下一首切歌、底色取封面主色。
 * 状态通过 sessionStorage.wujie_player 在页面间传递（播放页 side 已写入）。 */
(function(){
  if (window.__wujiePersistentPlayer) return;
  window.__wujiePersistentPlayer = true;

  var D = 'https://aka.doubaocdn.com/s/';
  var SINGLE_COVER = (window.DATA && DATA.single && DATA.single.photo) ? DATA.single.photo : '';
  var ALBUM_COVER = 'assets/rencuo.webp';
  var TRACKS = [
    {name:'心动一半', artist:'汤令山 Gareth.T', cover:SINGLE_COVER || ALBUM_COVER, audio:D+'EwV6bEXk7v'},
    {name:'认错', artist:'优客李林', cover:ALBUM_COVER, audio:D+'LxU3R28TRz'},
    {name:'Just For You', artist:'优客李林', cover:ALBUM_COVER, audio:D+'EkM2gYl6VJ'},
    {name:'谁能了解谁的寂寞', artist:'优客李林', cover:ALBUM_COVER, audio:D+'c2UUEIU8RW'},
    {name:'说不的心情', artist:'优客李林', cover:ALBUM_COVER, audio:D+'PZfqTySh0l'},
    {name:'Dream On', artist:'优客李林', cover:ALBUM_COVER, audio:D+'QXmV5IalYB'},
    {name:'你的愁、我的梦', artist:'优客李林', cover:ALBUM_COVER, audio:D+'AkWBlEUp4s'},
    {name:'Take It On The Run', artist:'优客李林', cover:ALBUM_COVER, audio:D+'VfSVArSjUs'},
    {name:'这一次我的名字叫做孤独', artist:'优客李林', cover:ALBUM_COVER, audio:D+'T2VOluhCjP'},
    {name:'祝福的歌', artist:'优客李林', cover:ALBUM_COVER, audio:D+'KXmgCqf49C'},
    {name:'逞强的假面', artist:'优客李林', cover:ALBUM_COVER, audio:D+'BWwzUiURNC'}
  ];
  var KEY = 'wujie_player';
  var idx = -1, colorFor = {};

  var CSS = '' +
    '.pp-bar{position:fixed;left:16px;right:16px;bottom:16px;z-index:80;max-width:560px;margin:0 auto;' +
    'display:flex;align-items:center;gap:14px;padding:10px 16px;border-radius:12px;' +
    'background:var(--pp-bg,linear-gradient(90deg,#4a1f1f,#2a1414))!important;' +
    'border:1px solid rgba(255,255,255,.28);box-shadow:0 12px 36px rgba(0,0,0,.55);' +
    'transform:translateY(150%);opacity:0;pointer-events:none;' +
    'transition:transform .5s cubic-bezier(.22,.7,.3,1),opacity .4s ease,background .5s ease}' +
    '.pp-bar.showing{transform:translateY(0);opacity:1;pointer-events:auto}' +
    '.pp-bar .pp-cover{width:52px;height:52px;border-radius:6px;overflow:hidden;flex-shrink:0;background:#111}' +
    '.pp-bar .pp-cover img{width:100%;height:100%;object-fit:cover;display:block}' +
    '.pp-bar .pp-meta{flex:1;min-width:0;cursor:pointer;padding:4px 6px;border-radius:8px}' +
    '.pp-bar .pp-meta:hover{background:rgba(255,255,255,.12)}' +
    '.pp-bar .pp-n{font-size:14px;font-weight:700;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
    '.pp-bar .pp-a{font-size:12px;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:2px}' +
    '.pp-bar .pp-ctrl{display:flex;align-items:center;gap:12px;flex-shrink:0}' +
    '.pp-bar .pp-ctrl button{background:transparent;border:none;color:#fff;cursor:pointer;display:flex;align-items:center;justify-content:center}' +
    '.pp-bar .pp-ctrl svg{width:18px;height:18px;fill:#fff}' +
    '.pp-bar .pp-ctrl .pp-play{width:34px;height:34px;background:#fff;border-radius:50%}' +
    '.pp-bar .pp-ctrl .pp-play svg{width:16px;height:16px;fill:#000}' +
    '.pp-overlay{position:fixed;inset:0;z-index:95;background:#000;overflow-y:auto;scrollbar-width:none;' +
    'transform:translateY(100%);visibility:hidden;transition:transform .48s cubic-bezier(.22,.7,.3,1),visibility .48s}' +
    '.pp-overlay.open{transform:translateY(0);visibility:visible}' +
    '.pp-overlay::-webkit-scrollbar{display:none}' +
    '.pp-overlay .pp-bg{position:absolute;left:0;right:0;top:0;height:70vh;background-size:cover;background-position:center;' +
    'filter:blur(48px);transform:scale(1.15);opacity:.5;pointer-events:none}' +
    '.pp-overlay .pp-shade{position:absolute;inset:0;pointer-events:none;' +
    'background:linear-gradient(180deg,rgba(0,0,0,.35) 0%,rgba(0,0,0,.1) 28%,rgba(0,0,0,.75) 68%,#000 100%)}' +
    '.pp-overlay .pp-back{position:absolute;left:18px;top:18px;z-index:4;width:38px;height:38px;border:none;' +
    'border-radius:50%;background:rgba(0,0,0,.55);color:#fff;font-size:28px;line-height:36px;cursor:pointer}' +
    '.pp-overlay .pp-scroll{position:relative;z-index:2;padding:9vh 24px 60px;text-align:center}' +
    '.pp-overlay .pp-bigcover{width:min(46vh,42vw);max-width:340px;aspect-ratio:1;margin:0 auto;border-radius:10px;' +
    'overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.65)}' +
    '.pp-overlay .pp-bigcover img{width:100%;height:100%;object-fit:cover;display:block}' +
    '.pp-overlay .pp-title{font-size:30px;font-weight:900;color:#fff;margin-top:30px;line-height:1.2}' +
    '.pp-overlay .pp-artist{font-size:15px;color:#fff;margin-top:8px}' +
    '.pp-overlay .pp-ctrl{display:flex;align-items:center;justify-content:center;gap:34px;margin:26px 0 10px}' +
    '.pp-overlay .pp-ctrl button{background:none;border:none;color:#fff;cursor:pointer;display:flex;align-items:center;justify-content:center}' +
    '.pp-overlay .pp-ctrl svg{width:26px;height:26px;fill:#fff}' +
    '.pp-overlay .pp-ctrl .pp-play{width:64px;height:64px;border-radius:50%;background:#fff}' +
    '.pp-overlay .pp-ctrl .pp-play svg{width:26px;height:26px;fill:#000;margin-left:3px}' +
    '.pp-overlay .pp-progress{display:flex;align-items:center;gap:12px;color:#fff;font-size:12px;max-width:520px;margin:8px auto 0}' +
    '.pp-overlay .pp-bar2{flex:1;height:4px;background:rgba(255,255,255,.28);border-radius:4px;position:relative;cursor:pointer}' +
    '.pp-overlay .pp-fill{position:absolute;left:0;top:0;bottom:0;width:0%;background:#fff;border-radius:4px}';

  var s = document.createElement('style');
  s.textContent = CSS;
  document.head.appendChild(s);

  var bar = document.createElement('div');
  bar.className = 'pp-bar'; bar.id = 'ppBar';
  bar.innerHTML = '<div class="pp-cover" id="ppCover"></div>' +
    '<div class="pp-meta" id="ppMeta"><div class="pp-n" id="ppName"></div><div class="pp-a" id="ppArtist"></div></div>' +
    '<div class="pp-ctrl">' +
      '<button id="ppPrev" title="上一首"><svg viewBox="0 0 24 24"><path d="M6 5h2v14H6zM20 5v14l-11-7z"/></svg></button>' +
      '<button class="pp-play" id="ppPlay" title="播放/暂停"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></button>' +
      '<button id="ppNext" title="下一首"><svg viewBox="0 0 24 24"><path d="M16 5h2v14h-2zM4 5l11 7-11 7z"/></svg></button>' +
    '</div>';
  var ov = document.createElement('div');
  ov.className = 'pp-overlay'; ov.id = 'ppOverlay';
  ov.innerHTML = '<div class="pp-bg" id="ppBg"></div><div class="pp-shade"></div>' +
    '<button class="pp-back" id="ppBack" title="收起">&#8249;</button>' +
    '<div class="pp-scroll"><div class="pp-bigcover" id="ppBigCover"></div>' +
    '<div class="pp-title" id="ppTitle"></div><div class="pp-artist" id="ppArtist2"></div>' +
    '<div class="pp-ctrl">' +
      '<button id="ppPrev2"><svg viewBox="0 0 24 24"><path d="M6 5h2v14H6zM20 5v14l-11-7z"/></svg></button>' +
      '<button class="pp-play" id="ppPlay2"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></button>' +
      '<button id="ppNext2"><svg viewBox="0 0 24 24"><path d="M16 5h2v14h-2zM4 5l11 7-11 7z"/></svg></button>' +
    '</div><div class="pp-progress"><span id="ppCur">0:00</span>' +
    '<div class="pp-bar2" id="ppBar2"><div class="pp-fill" id="ppFill"></div></div><span id="ppDur">0:00</span></div></div></div>';
  var audio = document.createElement('audio');
  audio.id = 'ppAudio'; audio.preload = 'metadata';
  document.body.appendChild(bar);
  document.body.appendChild(ov);
  document.body.appendChild(audio);

  function $(id){ return document.getElementById(id); }
  function fmt(t){
    if(!isFinite(t)||t<0) t=0;
    return Math.floor(t/60)+':'+(Math.floor(t%60)<10?'0':'')+Math.floor(t%60)+'';
  }
  function coverHTML(t){
    return t.cover && t.cover.trim()
      ? '<img src="'+t.cover+'" alt="'+t.name+'">'
      : '<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;color:#fff">&#9835;</div>';
  }
  var KNOWN = {'assets/rencuo.webp':[96,64,64]};
  function makeColor(p){
    var m=0.68;
    var rgb=[Math.round(p[0]*m),Math.round(p[1]*m),Math.round(p[2]*m)];
    var bright=[Math.min(255,rgb[0]+24),Math.min(255,rgb[1]+24),Math.min(255,rgb[2]+24)];
    return {bg:'linear-gradient(90deg,rgb('+rgb.join(',')+'),rgb('+bright.join(',')+'))',solid:'rgb('+rgb.join(',')+')'};
  }
  function fallbackFor(src){
    if(KNOWN[src]) return KNOWN[src];
    if(src && src.indexOf('data:image/')===0) return [150,168,190];
    return [96,64,64];
  }
  function dominantColor(src, cb){
    if(colorFor[src]){ cb(colorFor[src]); return; }
    var fb = makeColor(fallbackFor(src));
    var img = new Image();
    img.onload = function(){
      try{
        var c=document.createElement('canvas'); c.width=c.height=24;
        var x=c.getContext('2d'); x.drawImage(img,0,0,24,24);
        var d=x.getImageData(0,0,24,24).data, b={};
        for(var i=0;i<d.length;i+=4){
          if(d[i+3]<128) continue;
          var mx=Math.max(d[i],d[i+1],d[i+2]), mn=Math.min(d[i],d[i+1],d[i+2]);
          if(mx>242||mn<18||mx-mn<18) continue;
          var k=Math.round(d[i]/32)*32+','+Math.round(d[i+1]/32)*32+','+Math.round(d[i+2]/32)*32;
          b[k]=(b[k]||0)+1;
        }
        var best='',n=0; for(var k in b){ if(b[k]>n){n=b[k];best=k;} }
        var res = best ? makeColor(best.split(',').map(Number)) : fb;
        colorFor[src]=res; cb(res);
      }catch(e){ colorFor[src]=fb; cb(fb); }
    };
    img.onerror = function(){ colorFor[src]=fb; cb(fb); };
    img.src = src;
  }
  function applyColor(t){
    if(!t||!t.cover) return;
    $('ppBg').style.backgroundImage = 'url("'+t.cover+'")';
    dominantColor(t.cover, function(c){
      if(!c) return;
      bar.style.setProperty('--pp-bg', c.bg);
      $('ppBg').style.backgroundColor = c.solid;
    });
  }
  function syncIcon(){
    var path = audio.paused ? 'M8 5v14l11-7z' : 'M6 5h4v14H6zM14 5h4v14h-4z';
    $('ppPlay').innerHTML = '<svg viewBox="0 0 24 24"><path d="'+path+'"/></svg>';
    $('ppPlay2').innerHTML = '<svg viewBox="0 0 24 24"><path d="'+path+'"/></svg>';
  }
  function syncMini(){
    var t=TRACKS[idx]; if(!t) return;
    $('ppCover').innerHTML = coverHTML(t);
    $('ppName').textContent = t.name;
    $('ppArtist').textContent = t.artist;
    bar.classList.add('showing');
    applyColor(t);
  }
  function syncOverlay(){
    var t=TRACKS[idx]; if(!t) return;
    $('ppBigCover').innerHTML = coverHTML(t);
    $('ppTitle').textContent = t.name;
    $('ppArtist2').textContent = t.artist;
    applyColor(t);
    syncIcon();
  }
  function save(){
    if(idx<0) return;
    try{ sessionStorage.setItem(KEY, JSON.stringify({audio:TRACKS[idx].audio, t:audio.currentTime, paused:audio.paused})); }catch(e){}
  }
  function play(i, start){
    if(i<0||i>=TRACKS.length) return;
    idx=i;
    audio.src = TRACKS[i].audio;
    if(start && isFinite(start)){ try{ audio.currentTime=start; }catch(e){} }
    var p=audio.play(); if(p&&p.catch) p.catch(function(){});
    syncMini(); syncOverlay(); save();
  }
  function next(){ play((idx+1+TRACKS.length)%TRACKS.length); }
  function prev(){ play((idx-1+TRACKS.length)%TRACKS.length); }
  function toggle(){
    if(idx<0){ play(0); return; }
    if(audio.paused){ var p=audio.play(); if(p&&p.catch) p.catch(function(){}); }
    else audio.pause();
    syncIcon(); save();
  }
  function openOverlay(){ if(idx<0) play(0); ov.classList.add('open'); syncOverlay(); }
  function closeOverlay(){ ov.classList.remove('open'); save(); }

  $('ppMeta').addEventListener('click', openOverlay);
  $('ppCover').addEventListener('click', openOverlay);
  $('ppPrev').addEventListener('click', prev);
  $('ppNext').addEventListener('click', next);
  $('ppPlay').addEventListener('click', toggle);
  $('ppBack').addEventListener('click', closeOverlay);
  $('ppPrev2').addEventListener('click', prev);
  $('ppNext2').addEventListener('click', next);
  $('ppPlay2').addEventListener('click', toggle);
  $('ppBar2').addEventListener('click', function(e){
    if(!isFinite(audio.duration)) return;
    var r=this.getBoundingClientRect();
    audio.currentTime=Math.max(0,Math.min(1,(e.clientX-r.left)/r.width))*audio.duration;
  });
  audio.addEventListener('timeupdate', function(){
    var p=isFinite(audio.duration)?(audio.currentTime/audio.duration*100):0;
    $('ppFill').style.width=p+'%';
    $('ppCur').textContent=fmt(audio.currentTime);
    $('ppDur').textContent=fmt(audio.duration);
  });
  audio.addEventListener('play', syncIcon);
  audio.addEventListener('pause', syncIcon);
  audio.addEventListener('ended', next);
  window.addEventListener('beforeunload', save);

  /* 从播放页返回：恢复曲目、进度、播放状态，并让播放栏滑出 */
  function restore(){
    var st=null;
    try{ st=JSON.parse(sessionStorage.getItem(KEY)||'null'); }catch(e){}
    if(!st||!st.audio) return;
    var found=-1;
    for(var i=0;i<TRACKS.length;i++){ if(TRACKS[i].audio===st.audio){ found=i; break; } }
    if(found<0) return;
    idx=found;
    try{ audio.src=TRACKS[found].audio; if(st.t) audio.currentTime=st.t; }catch(e){}
    syncMini(); syncOverlay();
    if(!st.paused){ var p=audio.play(); if(p&&p.catch) p.catch(function(){}); }
  }
  restore();
  window.addEventListener('pageshow', function(e){ if(e.persisted) restore(); });
})();
