/* ================= 歌单详情页（独立页面 detail.html） ================= */
var detailEl = document.getElementById('detail');
var detailScroll = document.getElementById('detailScroll');
var heroCover = document.getElementById('heroCover');
var coverSlot = document.getElementById('coverSlot');
var topTitle = document.getElementById('detailTopTitle');
var detailOpen = false;
var detailMode = 'playlist'; // 'playlist' | 'single'

// 示例歌曲列表（之后可按你的数据替换）
var DEMO_TRACKS = [
  { name:'海阔天空', artist:'Beyond', dur:'5:26' },
  { name:'光辉岁月', artist:'Beyond', dur:'4:58' },
  { name:'真的爱你', artist:'Beyond', dur:'4:19' },
  { name:'岁月无声', artist:'Beyond', dur:'4:47' },
  { name:'情人', artist:'Beyond', dur:'5:12' },
  { name:'不再犹豫', artist:'Beyond', dur:'4:19' },
  { name:'长城', artist:'Beyond', dur:'5:32' },
  { name:'长城之外', artist:'Beyond', dur:'4:05' }
];

function renderDetailTracks(){
  var tracks = (detailMode === 'single')
    ? [{ name: DATA.single.title, artist: DATA.single.artist, dur: '4:18', photo: DATA.single.photo }]
    : DEMO_TRACKS;
  document.getElementById('trackList').innerHTML = tracks.map(function(t,i){
    var thumb = t.photo && t.photo.trim()
      ? '<img src="'+t.photo+'" alt="'+escapeHtml(t.name)+'">'
      : '<svg viewBox="0 0 24 24"><path d="M9 18V5l12-2v13M6 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6zm12-2a3 3 0 1 0 0-6 3 3 0 0 0 0 6z"/></svg>';
    return '<div class="track" data-track="'+i+'" style="animation:detailFadeUp .42s ease '+(260 + i*60)+'ms both">'+
      '<div class="no">'+(i+1)+'</div>'+
      '<div class="thumb">'+thumb+'</div>'+
      '<div class="tinfo"><div class="tname">'+escapeHtml(t.name)+'</div><div class="tartist">'+escapeHtml(t.artist)+'</div></div>'+
      '<div class="tdur">'+t.dur+'</div><div class="tmore">⋮</div>'+
    '</div>';
  }).join('');
}

// 打开详情页（传入歌单/专辑数据，默认你精选）
function openDetail(item, mode){
  item = item || DATA.feature;
  detailMode = mode || 'playlist';
  heroCover.innerHTML = coverHTML(item);
  document.getElementById('detailMini').innerHTML = coverHTML(item);
  document.getElementById('detailDesc').textContent = item.desc || (detailMode==='single' ? '单曲' : '');
  document.getElementById('detailOwner').textContent = detailMode==='single' ? item.artist : '无界音乐';
  document.getElementById('detailStats').textContent = detailMode==='single' ? '新上线单曲' : '224,201人收藏 · 7小时47分钟';
  topTitle.textContent = item.title || '';
  renderDetailTracks();
  // 触发信息区渐显动画（每次打开都重新播放）
  var body = document.querySelector('.detail-body');
  body.classList.remove('animate');
  void body.offsetWidth;
  body.classList.add('animate');
  detailEl.classList.add('open');
  detailOpen = true;
  layoutDetailCover();
  detailScroll.scrollTop = 0;
  updateDetailCover();
}

function closeDetail(){
  detailEl.classList.remove('open');
  detailOpen = false;
  document.getElementById('stickyBar').style.opacity = 0;
  topTitle.classList.remove('show');
}

var BIG, SMALL, cx0, cy0, tx, ty, SHRINK;
function layoutDetailCover(){
  var W = window.innerWidth;
  var H = window.innerHeight;
  BIG = Math.max(200, Math.min(W * 0.42, H * 0.46, 400));
  SMALL = 48;
  var searchH = document.querySelector('.detail-searchrow').offsetHeight || 118;
  cx0 = (W - BIG) / 2;
  cy0 = searchH + 8;
  tx = 76;
  ty = 17;
  SHRINK = BIG + 60;
  coverSlot.style.height = (BIG + 30) + 'px';
  heroCover.style.setProperty('--big', BIG + 'px');
  topTitle.style.left = (tx + SMALL + 16) + 'px';
  topTitle.style.top = (ty + 12) + 'px';
  document.getElementById('trackList').style.paddingBottom = (detailMode === 'single') ? (SHRINK + 'px') : '';
}

// 滚动驱动封面：从大图居中 -> 缩小 -> 吸附到左上角
function updateDetailCover(){
  if (!BIG) return;
  var s = detailScroll.scrollTop;
  var p = Math.min(s / SHRINK, 1);
  var e = p * p * (3 - 2 * p);
  var scale = 1 + (SMALL / BIG - 1) * e;
  var X = cx0 + (tx - cx0) * e;
  var Y = cy0 + (ty - cy0) * e;
  heroCover.style.transform = 'translate(' + X + 'px,' + Y + 'px) scale(' + scale + ')';
  var stickyBar = document.getElementById('stickyBar');
  stickyBar.style.opacity = e > 0.6 ? Math.min(1, (e - 0.6) / 0.25) : 0;
  if (e > 0.75) { topTitle.classList.add('show'); }
  else { topTitle.classList.remove('show'); }
}

detailScroll.addEventListener('scroll', updateDetailCover, { passive:true });
// 返回主页
document.getElementById('detailBack').addEventListener('click', function(){ goBack('index.html'); });
// 单曲详情页：点击歌曲跳转播放页
document.getElementById('trackList').addEventListener('click', function(e){
  if (detailMode !== 'single') return;
  if (!e.target.closest('.track')) return;
  location.href = 'single.html';
});
window.addEventListener('resize', function(){
  if (detailOpen) { layoutDetailCover(); updateDetailCover(); }
});

/* ===== 页面入口：根据 URL 参数决定显示内容 ===== */
(function initDetail(){
  var kind = getParam('kind');
  var item = DATA.feature, mode = 'playlist';
  if (kind === 'single') { item = DATA.single; mode = 'single'; }
  else if (kind === 'album') {
    var idx = Number(getParam('idx')) || 0;
    item = DATA.albums[idx] || DATA.feature;
  } else if (kind === 'quick') {
    var id = Number(getParam('id'));
    item = DATA.quick.filter(function(x){ return x.id === id; })[0] || DATA.feature;
  }
  openDetail(item, mode);
})();
