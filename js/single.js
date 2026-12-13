/* ================= 单曲详情页 ================= */
var singleEl = document.getElementById('single');
var singleScroll = document.getElementById('singleScroll');

function openSingle(){
  var s = DATA.single;
  var hasPhoto = !!(s.photo && s.photo.trim());
  var coverMarkup = coverHTML(s);
  document.getElementById('singleCoverBig').innerHTML = coverMarkup;
  // 背景：有图用图，无图用暗灰
  document.getElementById('singleBg').style.backgroundImage = hasPhoto ? 'url("'+s.photo+'")' : 'none';
  document.getElementById('singleBg').style.backgroundColor = hasPhoto ? 'transparent' : '#1c1c1c';
  document.getElementById('singleDetailTitle').textContent = s.title || '';
  document.getElementById('singleDetailArtist').textContent = s.artist || '';
  // 重置播放器状态
  var audio = document.getElementById('singleAudio');
  audio.pause();
  audio.currentTime = 0;
  setPlayIcon(false);
  document.getElementById('singleFill').style.width = '0%';
  document.getElementById('singleCur').textContent = '0:00';
  document.getElementById('singleDur').textContent = '0:00';
  renderLyrics();
  lastLyricIdx = -2;
  updateLyrics(0);
  if (audio.duration && isFinite(audio.duration)) {
    document.getElementById('singleDur').textContent =
      Math.floor(audio.duration/60) + ':' + (Math.floor(audio.duration%60)<10?'0':'') + Math.floor(audio.duration%60);
  }
  singleScroll.scrollTop = 0;
  singleEl.classList.remove('lyrics-view'); // 每次进入从封面视图开始
  // 重置飞行封面状态
  var flyEl = document.getElementById('flyCover');
  if (flyEl) { flyEl.style.display = 'none'; flyEl.classList.remove('note'); }
  var bigEl = document.getElementById('singleCoverBig');
  if (bigEl) bigEl.style.visibility = '';
  var tEl = document.getElementById('singleDetailTitle'), aEl = document.getElementById('singleDetailArtist');
  [tEl, aEl].forEach(function(el){ if(!el) return; el.style.cssText=''; });
  document.querySelectorAll('#single .fly-text').forEach(function(f){ f.remove(); });
  flyTitle = null;
  flyArtist = null;
  coverFlying = false;
  savedCoverRect = null;
  singleEl.classList.add('open');
  // 进入播放页即自动播放（由用户点击触发，符合浏览器自动播放策略）
  var pr = audio.play();
  if (pr && pr.catch) pr.catch(function(){});
}
function closeSingle(){
  document.getElementById('singleAudio').pause();
  setPlayIcon(false);
  var flyEl = document.getElementById('flyCover');
  if (flyEl) flyEl.style.display = 'none';
  singleEl.classList.remove('open');
  goBack('detail.html?kind=single');
}
document.getElementById('singleBack').addEventListener('click', closeSingle);

/* ================= 单曲播放器 ================= */
var LYRICS=[{"t":0.0,"s":"作词 : 易家扬"},{"t":1.0,"s":"作曲 : Gareth.T/Nic Tsui"},{"t":2.0,"s":"编曲 : Devlin Chen/Gareth.T/曹玮/Nic Tsui/叶崇恩"},{"t":14.95,"s":"绝无仅有的晚安"},{"t":18.63,"s":"月光在万物之上"},{"t":22.19,"s":"我要牵手却没胆量"},{"t":25.63,"s":"没取名字的海滩"},{"t":29.95,"s":"春天被冬天喜欢"},{"t":33.71,"s":"孤独的瞧着远方"},{"t":37.19,"s":"别独自把未来写完"},{"t":40.59,"s":"或许可以说早安"},{"t":44.35,"s":"不敢说从此这两个字 梦里没有倒影"},{"t":52.15,"s":"那半糖的相遇 那微酸的别离"},{"t":59.07,"s":"我们把心动一半 两个人同行的傍晚"},{"t":66.59,"s":"怕只用星光 无法填满"},{"t":70.59,"s":"都别辜负这种喜欢"},{"t":74.39,"s":"于是心动一半"},{"t":77.79,"s":"我这次真的想大喊"},{"t":81.55,"s":"回忆的降落伞 落在手掌上"},{"t":85.67,"s":"没有之一 你是唯一的亮"},{"t":105.03,"s":"时间比蜗牛还慢"},{"t":108.79,"s":"胡扯些昨日勇敢"},{"t":112.23,"s":"不相信我这男子汉"},{"t":115.59,"s":"告白可以那么烂"},{"t":119.83,"s":"爱是个疯字还是疯子 答案沉入海里"},{"t":127.19,"s":"那笑脸的谜语 那哭脸的无题"},{"t":134.03,"s":"我们把心动一半 两个人同行的傍晚"},{"t":141.59,"s":"怕只用星光 无法填满"},{"t":145.63,"s":"都别辜负这种喜欢"},{"t":149.35,"s":"于是心动一半"},{"t":152.79,"s":"我这次真的想大喊"},{"t":156.55,"s":"回忆的降落伞 落在手掌上"},{"t":160.67,"s":"没有之一 你是唯一的亮"},{"t":167.83,"s":"心跳很慢 不想从你的回眸中看到遗忘"},{"t":179.07,"s":"我不怕心动一半 把想你变成新习惯"},{"t":186.63,"s":"拿无声暮光 交换夕阳"},{"t":190.67,"s":"给我一天说出喜欢"},{"t":194.39,"s":"那天心动一半"},{"t":197.79,"s":"哪怕说未来可能困难"},{"t":202.47,"s":"去 等看天亮"},{"t":205.67,"s":"两人一心 牵手心跳沙滩"},{"t":228.37,"s":"音频工程师 : Chen Chia Ying"},{"t":228.82,"s":"吉他 : Nic Tsui"},{"t":229.28,"s":"鼓 : Devlin Chen"},{"t":229.73,"s":"钢琴 : 叶崇恩"},{"t":230.19,"s":"人声 : Gareth.T"},{"t":230.64,"s":"贝斯 : 曹玮"},{"t":231.09,"s":"母带工程师 : Randy Merrill"},{"t":231.55,"s":"艺人制作统筹 : Nicholas Cheung"},{"t":232.0,"s":"吉他录音 : Chen Chia Ying/Shang Po Lin"},{"t":232.46,"s":"人声录音工程师 : Chen Chia Ying/Shang Po Lin"},{"t":232.91,"s":"混音师 : Heidi Wang"}];
var audioEl = document.getElementById('singleAudio');
var playBtn = document.getElementById('singlePlayBtn');
var fillEl = document.getElementById('singleFill');
var barEl = document.getElementById('singleBar');
var curEl = document.getElementById('singleCur');
var durEl = document.getElementById('singleDur');
var PLAY_PATH = 'M8 5v14l11-7z';
var PAUSE_PATH = 'M6 5h4v14H6zM14 5h4v14h-4z';

// 渲染歌词
var lyricListEl = document.getElementById('lyricList');
var lyricEls = [];
function renderLyrics(){
  lyricListEl.innerHTML = LYRICS.map(function(l,i){
    return '<div class="lyric-line" data-i="'+i+'">'+escapeHtml(l.s)+'</div>';
  }).join('');
  lyricEls = Array.prototype.slice.call(lyricListEl.querySelectorAll('.lyric-line'));
}
var lastLyricIdx = -2;
function updateLyrics(cur){
  var idx = -1;
  for (var i=0;i<LYRICS.length;i++){
    if (LYRICS[i].t <= cur + 0.15) idx = i; else break;
  }
  if (idx === lastLyricIdx) return;
  lastLyricIdx = idx;
  lyricEls.forEach(function(el,i){
    el.classList.toggle('active', i === idx);
    el.classList.toggle('sung', i < idx);
  });
  if (idx >= 0 && lyricEls[idx]) {
    var el = lyricEls[idx];
    var target = el.offsetTop - lyricListEl.clientHeight/2 + el.clientHeight/2;
    lyricListEl.scrollTo({ top: target, behavior:'smooth' });
  }
}
/* ===== 点击大封面：封面缩小滑到左上角变成音符（隐藏的返回入口） ===== */
var coverBigEl = document.getElementById('singleCoverBig');
var flyCover = document.getElementById('flyCover');
var singleTitleEl = document.getElementById('singleDetailTitle');
var singleArtistEl = document.getElementById('singleDetailArtist');
var coverFlying = false;
var savedCoverRect = null;
var flyTitle = null, flyArtist = null;
var FLY_MS = 540;

// 创建与原文字像素级重合的飞行层：测量文字真实边界，消除对齐跳变
function makeFlyText(src){
  var range = document.createRange();
  range.selectNodeContents(src);
  var tr = range.getBoundingClientRect();
  var cs = getComputedStyle(src);
  var fly = document.createElement('div');
  fly.className = 'fly-text';
  fly.textContent = src.textContent;
  fly.style.left = tr.left + 'px';
  fly.style.top = (src.getBoundingClientRect().top) + 'px';
  fly.style.font = cs.font;
  fly.style.fontWeight = cs.fontWeight;
  fly.style.fontSize = cs.fontSize;
  fly.style.color = cs.color;
  fly.style.lineHeight = cs.lineHeight;
  document.getElementById('single').appendChild(fly);
  src.style.visibility = 'hidden';
  return { el:fly, left:tr.left, top:src.getBoundingClientRect().top, fontSize:cs.fontSize, lineHeight:cs.lineHeight };
}

function flyCoverToNote(){
  if (coverFlying) return;
  coverFlying = true;
  var rect = coverBigEl.getBoundingClientRect();
  savedCoverRect = { left: rect.left, top: rect.top, width: rect.width, height: rect.height };
  // 用真实封面内容构建飞行层，先瞬间放到封面当前所在位置（视觉无跳变）
  var s = DATA.single;
  var hasPhoto = !!(s.photo && s.photo.trim());
  var art = hasPhoto
    ? '<img src="'+s.photo+'" alt="">'
    : '<div class="ph"><span class="num" style="width:64px;height:64px;font-size:26px">'+s.id+'</span></div>';
  flyCover.innerHTML = '<div class="fly-art">'+art+'</div>';
  flyCover.style.transition = 'none';
  flyCover.style.left = rect.left + 'px';
  flyCover.style.top = rect.top + 'px';
  flyCover.style.width = rect.width + 'px';
  flyCover.style.height = rect.height + 'px';
  flyCover.classList.remove('note');
  flyCover.style.display = 'block';
  // 原封面隐形，由飞行层接管
  coverBigEl.style.visibility = 'hidden';

  // 标题/歌手：创建独立飞行层（与原文字像素级重合），随封面一起飞向左上角
  flyTitle = makeFlyText(singleTitleEl);
  flyArtist = makeFlyText(singleArtistEl);
  flyTitle.el.style.display = 'block';
  flyArtist.el.style.display = 'block';

  singleEl.classList.add('lyrics-view');
  singleScroll.scrollTop = 0;
  // 强制回流后开启过渡：封面缩到左上角、标题跟到封面右侧
  void flyCover.offsetWidth;
  flyCover.style.transition = '';
  requestAnimationFrame(function(){
    flyCover.style.left = '20px';
    flyCover.style.top = '20px';
    flyCover.style.width = '48px';
    flyCover.style.height = '48px';
    flyCover.classList.add('note');
    var ease = 'left .52s cubic-bezier(.22,.7,.3,1),top .52s cubic-bezier(.22,.7,.3,1),font-size .32s ease';
    flyTitle.el.style.transition = ease;
    flyArtist.el.style.transition = ease;
    flyTitle.el.style.left = '78px';  flyTitle.el.style.top = '18px';  flyTitle.el.style.fontSize = '16px';
    flyArtist.el.style.left = '78px'; flyArtist.el.style.top = '44px'; flyArtist.el.style.fontSize = '12px';
  });
  // 布局过渡期间先更新高亮；待布局稳定后再精确定位歌词滚动
  lastLyricIdx = -2;
  updateLyrics(audioEl.currentTime);
  setTimeout(function(){
    lastLyricIdx = -2;
    updateLyrics(audioEl.currentTime);
    coverFlying = false;
  }, FLY_MS);
}

function flyCoverBack(){
  if (coverFlying || !savedCoverRect) return;
  coverFlying = true;
  // 立即开始恢复整体布局：hero 展开、进度条/按钮/歌词归位，与封面飞行同步平滑进行
  singleEl.classList.remove('lyrics-view');
  singleScroll.scrollTop = 0;
  // 封面飞回原位（保持显示）
  flyCover.classList.remove('note');
  flyCover.style.left = savedCoverRect.left + 'px';
  flyCover.style.top = savedCoverRect.top + 'px';
  flyCover.style.width = savedCoverRect.width + 'px';
  flyCover.style.height = savedCoverRect.height + 'px';
  // 标题/歌手飞行层跟着封面一起真实滑回原位（无淡入淡出）
  if (flyTitle && flyArtist) {
    var ease = 'left .52s cubic-bezier(.22,.7,.3,1),top .52s cubic-bezier(.22,.7,.3,1),font-size .32s ease';
    flyTitle.el.style.transition = ease;
    flyArtist.el.style.transition = ease;
    flyTitle.el.style.left = flyTitle.left + 'px';
    flyTitle.el.style.top = flyTitle.top + 'px';
    flyTitle.el.style.fontSize = flyTitle.fontSize;
    flyArtist.el.style.left = flyArtist.left + 'px';
    flyArtist.el.style.top = flyArtist.top + 'px';
    flyArtist.el.style.fontSize = flyArtist.fontSize;
  }
  setTimeout(function(){
    // 飞行结束：飞行层已与原标题位置像素级重合，无缝切回原元素
    coverBigEl.style.visibility = '';
    flyCover.style.display = 'none';
    if (flyTitle && flyArtist) {
      flyTitle.el.remove();
      flyArtist.el.remove();
      flyTitle = null;
      flyArtist = null;
    }
    singleTitleEl.style.visibility = '';
    singleArtistEl.style.visibility = '';
    lastLyricIdx = -2;
    updateLyrics(audioEl.currentTime);
    coverFlying = false;
  }, FLY_MS);
}

coverBigEl.addEventListener('click', flyCoverToNote);
flyCover.addEventListener('click', flyCoverBack);
// 兼容旧按钮（已隐藏）
document.getElementById('backToCover').addEventListener('click', function(e){
  e.stopPropagation();
  flyCoverBack();
});

// 点击歌词跳转
lyricListEl.addEventListener('click', function(e){
  var line = e.target.closest('.lyric-line');
  if (!line) return;
  var i = Number(line.getAttribute('data-i'));
  if (audioEl.duration && isFinite(audioEl.duration)) {
    audioEl.currentTime = Math.min(LYRICS[i].t, audioEl.duration - 0.1);
  }
});

function fmtTime(sec){
  if (!isFinite(sec) || sec < 0) return '0:00';
  var m = Math.floor(sec / 60);
  var ss = Math.floor(sec % 60);
  return m + ':' + (ss < 10 ? '0' : '') + ss;
}
function setPlayIcon(playing){
  playBtn.querySelector('path').setAttribute('d', playing ? PAUSE_PATH : PLAY_PATH);
  playBtn.title = playing ? '暂停' : '播放';
}
function togglePlay(){
  if (audioEl.paused) {
    var pr = audioEl.play();
    if (pr && pr.catch) pr.catch(function(){});
  } else {
    audioEl.pause();
  }
}
playBtn.addEventListener('click', togglePlay);
audioEl.addEventListener('play', function(){ setPlayIcon(true); });
audioEl.addEventListener('pause', function(){ setPlayIcon(false); });
audioEl.addEventListener('ended', function(){
  setPlayIcon(false);
  audioEl.currentTime = 0;
  fillEl.style.width = '0%';
  curEl.textContent = '0:00';
});
function syncDuration(){
  if (audioEl.duration && isFinite(audioEl.duration)) durEl.textContent = fmtTime(audioEl.duration);
}
audioEl.addEventListener('loadedmetadata', syncDuration);
// 元数据可能已在监听器绑定前加载完成，主动同步一次
if (audioEl.readyState >= 1) syncDuration();
audioEl.addEventListener('timeupdate', function(){
  var d = audioEl.duration;
  var c = audioEl.currentTime;
  curEl.textContent = fmtTime(c);
  if (d && isFinite(d)) fillEl.style.width = (c / d * 100) + '%';
  updateLyrics(c);
});
// 进度条点击/拖拽跳转
function seekFromEvent(e){
  var rect = barEl.getBoundingClientRect();
  var x = (e.touches ? e.touches[0].clientX : e.clientX) - rect.left;
  var ratio = Math.max(0, Math.min(1, x / rect.width));
  if (audioEl.duration && isFinite(audioEl.duration)) {
    audioEl.currentTime = ratio * audioEl.duration;
    fillEl.style.width = (ratio * 100) + '%';
    curEl.textContent = fmtTime(audioEl.currentTime);
  }
}
barEl.addEventListener('mousedown', function(e){
  barEl.classList.add('dragging');
  seekFromEvent(e);
  function mv(ev){ seekFromEvent(ev); }
  function up(){ barEl.classList.remove('dragging'); document.removeEventListener('mousemove', mv); document.removeEventListener('mouseup', up); }
  document.addEventListener('mousemove', mv);
  document.addEventListener('mouseup', up);
});
barEl.addEventListener('touchstart', function(e){ barEl.classList.add('dragging'); seekFromEvent(e); }, {passive:true});
barEl.addEventListener('touchmove', function(e){ seekFromEvent(e); }, {passive:true});
barEl.addEventListener('touchend', function(){ barEl.classList.remove('dragging'); });

/* 页面入口：进入即打开播放页并自动播放 */
openSingle();
