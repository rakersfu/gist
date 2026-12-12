# curl -s "https://raw.githubusercontent.com/rakersfu/gist/main/html_template.py" | tee /media/html_template.py > /dev/null 2>&1 && echo "下载完成"
# -----------------------------------------------------------------------------
# 前端逻辑变更摘要
# -----------------------------------------------------------------------------
# [CSS]      : 在 </style> 前新增 .v-spinner 缓冲转圈样式。
# [Init]     : 在 let isLoading = false; 后新增 warmVideo() 及 preloadObserver (IO)。
# [Render]   : renderTile 视频段中，mouseenter 触发预热，IO 观察辅助预热（保留兜底）。
# [Player]   : createPlayer 内新增 spinner 节点，并监听 waiting/playing 事件。
# [Toggle]   : togglePlay 统一执行 warmVideo；失败则复位 dataset.loaded；按需显隐 spinner。
# [Cleanup]  : clearGrid 中补充 preloadObserver.unobserve，防止 IO 持有已移除节点。
# -----------------------------------------------------------------------------

# 桌面端：滚到视频瓦片，Network 会看到 metadata 请求（原本只在悬停时发）。
# 手机端：滚动停下后立即点播放 → 应立即出现白色转圈，首播明显快于改前。
# 失败重试：飞行模式下点播放 → 转圈出现后消失并报错；恢复网络再点可正常播放。
# 切相册：从中途切到另一个相册，Network 不应继续请求旧相册视频，控制台无报错。
# 音频不受影响：音频仍走 media.src = item.file 立即绑定，行为不变。

import json


def generate_html(batch_size=30):
  # [FIX-12] batch_size 参数原先未生效，改为真正注入到 JS 的 BATCH_SIZE
  try:
    batch_size = max(1, int(batch_size))
  except (TypeError, ValueError):
    batch_size = 30
  return rf"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8">
<title>我的私人多媒体博物馆</title>
<link rel="icon" href="./icons/favicon.ico" type="image/x-icon">
<link rel="shortcut icon" href="./icons/favicon.ico" type="image/x-icon">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  *, ::before, ::after {{
    box-sizing: border-box;
    border-width: 0;
    border-style: solid;
    border-color: currentColor;
  }}
  html {{
    line-height: 1.5;
    -webkit-text-size-adjust: 100%;
    -moz-tab-size: 4;
    tab-size: 4;
    -webkit-tap-highlight-color: transparent;
  }}
  body {{ margin: 0; line-height: inherit; }}
  h1, h2, h3, h4, h5, h6 {{ font-size: inherit; font-weight: inherit; margin: 0; }}
  blockquote, dl, dd, figure, p, pre {{ margin: 0; }}
  ol, ul, menu {{ list-style: none; margin: 0; padding: 0; }}
  a {{ color: inherit; text-decoration: inherit; }}
  b, strong {{ font-weight: bolder; }}
  small {{ font-size: 80%; }}
  sub, sup {{ font-size: 75%; line-height: 0; position: relative; vertical-align: baseline; }}
  sub {{ bottom: -0.25em; }}
  sup {{ top: -0.5em; }}
  button, input, optgroup, select, textarea {{
    font-family: inherit;
    font-feature-settings: inherit;
    font-variation-settings: inherit;
    font-size: 100%;
    font-weight: inherit;
    line-height: inherit;
    color: inherit;
    margin: 0;
    padding: 0;
  }}
  button, select {{ text-transform: none; }}
  button, [type="button"], [type="reset"], [type="submit"] {{
    -webkit-appearance: button;
    background-color: transparent;
    background-image: none;
  }}
  :-moz-focusring {{ outline: auto; }}
  ::-webkit-inner-spin-button,
  ::-webkit-outer-spin-button {{ height: auto; }}
  [type="search"] {{ -webkit-appearance: textfield; outline-offset: -2px; }}
  ::-webkit-search-decoration {{ -webkit-appearance: none; }}
  ::-webkit-file-upload-button {{ -webkit-appearance: button; font: inherit; }}
  textarea {{ resize: vertical; }}
  input::placeholder, textarea::placeholder {{ opacity: 1; color: #9ca3af; }}
  button, [role="button"] {{ cursor: pointer; }}
  :disabled {{ cursor: default; }}
  img, svg, video, canvas, audio, iframe, embed, object {{
    display: block;
    vertical-align: middle;
  }}
  img, video {{ max-width: 100%; height: auto; }}
  summary {{ display: list-item; }}
  [hidden] {{ display: none; }}

  /* [FIX] 2026-12-08 reset 把标题字号/字重归零，这里补回设计意图 */
  h1, h2, h3, h4, h5, h6 {{ font-weight: 700; }}
  #welcome h1 {{ font-size: 1.9rem; margin: 0 0 12px; }}

  /* ===以下为原有规则，全部保持「无层 + 原顺序」，一行未改=== */
  :root {{ --tile-size: 160px; }}
  [data-theme="light"] {{ --bg:#ffffff; --text:#111827; --muted-bg:#f3f4f6; --accent:#3b82f6; }}
  [data-theme="dark"]   {{ --bg:#0b0f1a; --text:#e5e7eb; --muted-bg:#1f2937; --accent:#60a5fa; }}
  [data-theme="blue"]   {{ --bg:#0f172a; --text:#e2e8f0; --muted-bg:#1e293b; --accent:#3b82f6; }}
  [data-theme="green"]  {{ --bg:#0b1f18; --text:#e7f5ec; --muted-bg:#123528; --accent:#10b981; }}
  html,body {{height:100%;margin:0;background:var(--bg);color:var(--text);
    font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;}}
  .layout {{display:grid;grid-template-columns:280px 1fr;gap:16px;padding:16px;align-items:start;}}
  @media (max-width:768px) {{.layout {{grid-template-columns:1fr;}}}}
  aside {{background:var(--muted-bg);border-radius:12px;padding:16px;display:flex;flex-direction:column;
    position:sticky;top:16px;max-height:calc(100vh - 32px);overflow:hidden;}}
  .nav-scroll {{flex:1 1 auto;min-height:0;overflow-y:auto;overflow-x:hidden;padding-right:4px;}}
  .aside-actions {{margin-top:auto;display:flex;flex-direction:column;gap:12px;padding-top:16px;flex-shrink:0;}}
  button {{padding:10px 16px;border-radius:10px;background:rgba(255,255,255,0.1);
    color:var(--text);border:1px solid rgba(0,0,0,0.1);cursor:pointer;transition:all .3s;}}
  button:hover {{background:var(--accent);color:#fff;}}
  .group-title {{
    width:100%;padding:0.9rem 0.5rem;border-radius:10px;background:rgba(0,0,0,0.06);
    cursor:pointer;display:flex;align-items:center;gap:0;transition:all 0.35s ease;
    position:relative;overflow:hidden;
  }}
  .group-title::before {{
    content:"";width:22px;height:22px;background:var(--accent);border-radius:5px;
    flex-shrink:0;box-shadow:0 3px 8px rgba(0,0,0,0.2);transition:all 0.35s ease;
    margin:0 0 0 0;
  }}
  .group-title::after {{
    content:"";position:absolute;top:5px;left:4px;width:9px;height:4px;
    background:var(--bg);border-radius:2px 2px 0 0;
  }}
  .group-title .group-name {{
    opacity:1;color:var(--text);font-weight:600;white-space:nowrap;
    overflow:hidden;text-overflow:ellipsis;flex:1;transition:all 0.35s ease;
    margin:0;
    display:block;
  }}
  .group-title:hover {{background:var(--accent);transform:translateX(6px);}}
  .group-title:hover .group-name {{color:#fff !important;font-weight:800;text-shadow:0 2px 10px rgba(0,0,0,0.7);}}
  .group-title:hover::before {{background:#fff;box-shadow:0 4px 20px rgba(0,0,0,0.4);}}

  .tree {{
    list-style:none;margin:0;padding:0;user-select:none;
  }}
  .tree .children {{
    list-style:none;margin:0 0 0 10px;padding-left:10px;
    border-left:1px dashed rgba(128,128,128,0.45);
    display:none;
    overflow:hidden;
  }}
  .tree .node.open > .children {{display:block;}}
  .tree .node > .group-title {{width:100%;}}
  .tree-arrow {{
    flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;
    width:14px;height:14px;color:var(--accent);cursor:pointer;
    transition:transform .2s ease;margin:0 3px 0 0;
  }}
  .tree-arrow svg {{ width:14px; height:14px; display:block; fill:currentColor; }}
  .node.open > .group-title .tree-arrow {{transform:rotate(90deg);}}

  .grid-wall {{display:grid;grid-template-columns:repeat(auto-fill,minmax(var(--tile-size),1fr));gap:16px;}}

  .tile {{
    position:relative;border-radius:12px;background:rgba(255,255,255,0.08);
    border:1px solid rgba(0,0,0,0.1);box-shadow:0 3px 8px rgba(0,0,0,0.08);
    padding:6px;overflow:hidden;transition:transform .3s ease,box-shadow .3s ease;
  }}
  .tile:hover {{transform:translateY(-6px);box-shadow:0 16px 32px rgba(0,0,0,0.2);z-index:10;}}

  .preview-box {{
    position:relative;width:100%;aspect-ratio:1/1;overflow:hidden;border-radius:8px;
  }}

  .tile-img {{ width:100%; height:100%; object-fit:cover; display:block; }}

  .image-wrapper {{
    position:relative;width:100%;border-radius:8px;overflow:hidden;background:#000;
    aspect-ratio:1/1;cursor:pointer;
  }}
  .image-wrapper .tile-img {{
    position:absolute;inset:0;width:100%;height:100%;object-fit:cover;
  }}

  .overlay {{ position:absolute; inset:0; background:rgba(0,0,0,0.28); border-radius:8px; }}

  .video-wrapper,.audio-wrapper {{
    position:relative;width:100%;background:#000;border-radius:8px;overflow:hidden;
    cursor:pointer;aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;
  }}
  .video-wrapper video {{width:100%;height:100%;object-fit:cover;transition:object-fit .3s ease, background .3s ease;}}
  .playing video {{ object-fit:contain; }}
  :fullscreen video,
  video:fullscreen {{
    width: 100%; height: 100%; object-fit: contain;
    background: black; display: block; margin: 0 auto;
  }}
  .audio-wrapper audio {{display:none;}}
  .audio-wrapper .thumb {{font-size:48px;color:var(--accent);}}

  .custom-player {{
    position:absolute;bottom:28px;left:8px;right:8px;
    background:rgba(0,0,0,0.42)!important;
    border-radius:12px;padding:9px 10px;color:#fff;font-size:0.86rem;
    z-index:12!important;
    backdrop-filter:blur(16px) saturate(180%);
    opacity:0;
    transform:translateY(6px);
    box-shadow:0 8px 24px rgba(0,0,0,0.25);
    transition:all 0.38s cubic-bezier(0.22,1,0.36,1);
  }}
  .custom-player:hover {{
    transform:translateY(4px) scale(1.02);
    box-shadow:0 14px 36px rgba(0,0,0,0.35);
  }}
  .video-wrapper:hover .custom-player,
  .audio-wrapper:hover .custom-player,
  .playing .custom-player {{
    opacity:1;
    transform:translateY(0);
  }}

  .custom-controls {{display:flex;align-items:center;gap:8px;flex-wrap:wrap;min-height:38px;}}
  .custom-controls input[type="range"] {{flex:none;width:60%;height:6px;background:#444;border-radius:3px;}}
  .custom-controls input[type="range"]::-webkit-slider-thumb,
  .custom-controls input[type="range"]::-moz-range-thumb {{
    width:18px;height:18px;background:var(--accent);border-radius:50%;
    box-shadow:0 0 12px rgba(255,255,255,0.5);
  }}

  /* ====== 极致紧凑模式 (Compact Mode) - 修正版======= */
  .tile.compact .time {{ display: none !important; }}
  .tile.compact .progress {{ display: none !important; }}

  .tile.compact .custom-controls {{
    min-height: 28px;
    gap: 4px;
    padding: 0 4px;
    justify-content: center; /* 居中排列剩余按钮 */
  }}

  .tile.compact .play {{
    width: 30px;
    height: 30px;
    flex-shrink: 0;
    padding: 0;
  }}
  .tile.compact .play svg {{
    width: 18px;
    height: 18px;
  }}

  .tile.compact .pip,
  .tile.compact .fs,
  .tile.compact .loop {{
    font-size: 1.0rem; /* 缩小字体 */
    line-height: 1;
    padding: 0;
    width: auto;
    height: auto;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    opacity: 0.8;
  }}
  .tile.compact .pip:hover,
  .tile.compact .fs:hover,
  .tile.compact .loop:hover {{
    opacity: 1;
    transform: scale(1.2);
  }}

  .modal {{position:fixed;inset:0;background:rgba(0,0,0,0.96);display:none;align-items:center;justify-content:center;
    z-index:999;padding:2rem;}}
  .modal.open {{display:flex;}}
  .modal-content {{position:relative;background:#000;border-radius:16px;overflow:hidden;}}
  .modal-content img {{max-width:95vw;max-height:90vh;object-fit:contain;}}
  #modal-img {{cursor:grab;user-select:none;}}
  #modal-img:active {{cursor:grabbing;}}
  .modal-close {{position:absolute;top:18px;right:18px;width:52px;height:52px;background:rgba(0,0,0,0.4);color:red;border:none;
    border-radius:50%;font-size:30px;cursor:pointer;z-index:12;display:flex;align-items:center;justify-content:center;}}
  .modal-close:hover {{background:rgba(0,0,0,0.6);transform:scale(1.1);}}
  .modal-nav {{position:absolute;top:50%;transform:translateY(-50%);width:64px;height:64px;background:rgba(0,0,0,0.2);color:#fff;
    border:none;border-radius:50%;cursor:pointer;z-index:12;display:flex;align-items:center;justify-content:center;
    backdrop-filter:blur(16px);transition:all .35s;}}
  .modal-nav:hover {{background:rgba(0,0,0,0.6);transform:translateY(-50%) scale(1.15);}}
  .modal-prev {{left:20px;}}
  .modal-next {{right:20px;}}
  .modal-prev::before {{ content: "❮" !important; font-size: 48px !important; }}
  .modal-next::before {{ content: "❯" !important; font-size: 48px !important; }}
  .modal-counter {{position:absolute;bottom:24px;left:50%;transform:translateX(-50%);
    background:rgba(0,0,0,0.7);color:#fff;padding:10px 24px;border-radius:40px;font-size:1.1rem;z-index:12;}}
  .modal-rotate {{position:absolute;top:18px;left:18px;width:52px;height:52px;background:rgba(0,0,0,0.4);color:#3b82f6;border:none;
    border-radius:50%;font-size:28px;cursor:pointer;z-index:12;display:flex;align-items:center;justify-content:center;}}
  .modal-rotate:hover {{background:rgba(0,0,0,0.6);animation:breathe 2s ease-in-out infinite;}}
  .modal-rotate:hover span {{animation:spin 1s linear infinite;}}
  .custom-controls .play {{display:inline-flex;align-items:center;justify-content:center;}}
  .custom-controls .play svg {{width:28px;height:28px;fill:currentColor;}}
  .custom-controls .play .play-icon {{display:block;}}
  .custom-controls .play .pause-icon {{display:none;}}
  .playing .custom-controls .play .play-icon {{display:none;}}
  .playing .custom-controls .play .pause-icon {{display:block;}}
  .playing .overlay {{ opacity: 0 !important; transition: opacity 0.42s cubic-bezier(0.22,1,0.36,1); }}
  .custom-controls .pip,.custom-controls .fs,.custom-controls .loop {{font-size:1.4rem;line-height:1;cursor:pointer}}
  .custom-controls .pip:hover,
  .custom-controls .fs:hover,
  .custom-controls .loop:hover {{
    transform:scale(1.32);
    transition:all .23s cubic-bezier(.34,1.56,.64,1);
    will-change:transform;
  }}
  .custom-controls .play:active {{
    transform:scale(0.9)!important;
    will-change:transform;
  }}

  .filename {{
    position:absolute;
    bottom:0; left:0; right:0;
    padding:18px 12px 10px;
    background:linear-gradient(180deg,transparent 0%,rgba(0,0,0,0.78) 100%);
    color:#fff; font-size:0.86rem; font-weight:600;
    overflow:hidden; white-space:nowrap;
    z-index:9;
    display:flex; align-items:flex-end; justify-content:center;
    pointer-events:none;
  }}

  .filename span {{
    display:inline-block;
    white-space:nowrap;
    animation:none;
    line-height:1.4;
  }}

  .filename span.scroll {{
    display:inline-block;
    animation: marquee 20s linear infinite;
  }}

  .filename span.no-scroll {{
    display:block;
    margin:0 auto;
    text-align:center;
    animation: glow 4s ease-in-out infinite alternate;
    transform: translateY(2px);
  }}

  .playing .filename span.scroll {{
    color:var(--accent);
    font-weight:800;
    text-shadow:0 0 16px var(--accent), 0 0 30px var(--accent);
  }}

  .playing .filename span.no-scroll {{
      color:var(--accent);
      font-weight:800;
      text-shadow:0 0 16px var(--accent), 0 0 30px var(--accent);
      animation: glow 2.5s ease-in-out infinite;
  }}

  @keyframes marquee {{
    0%   {{ transform: translateX(100%); }}
    100% {{ transform: translateX(-100%); }}
  }}

  @keyframes glow {{
    0%   {{ opacity:0.8; text-shadow:0 0 12px rgba(255,255,255,0.7); }}
    50%  {{ opacity:1; text-shadow:0 0 40px var(--accent),0 0 70px var(--accent); }}
    100% {{ opacity:0.9; text-shadow:0 0 16px var(--accent); }}
  }}

  #search-box {{ color:var(--text);background:var(--muted-bg);border:1px solid var(--accent);caret-color:var(--accent); }}
  #search-box::placeholder {{ color:var(--text);opacity:0.9;font-weight:500; }}
  @keyframes flash {{
    0%   {{ color: var(--accent); opacity: 1; }}
    50%  {{ color: #fff; opacity: 0.5; }}
    100% {{ color: var(--accent); opacity: 1; }}
  }}
  html{{scroll-behavior:smooth;}}
  #back-to-top{{position:fixed;bottom:30px;right:30px;width:48px;height:48px;
    border-radius:50%;background:var(--accent);color:#fff;border:none;cursor:pointer;
    font-size:20px;display:none;box-shadow:0 4px 12px rgba(0,0,0,.3);transition:.3s;
    z-index:1000;}}
  #back-to-top:hover{{opacity:.85;transform:scale(1.05);}}
  @keyframes spin {{from{{transform:rotate(0deg);}}to{{transform:rotate(360deg);}}}}
  @keyframes breathe {{0%{{transform:scale(1);}}50%{{transform:scale(1.15);}}100%{{transform:scale(1);}}}}
  #load-progress.complete {{animation:flash 1s ease-in-out 3;}}

  /* ==== [FIX-PLAY] 播放按钮不可见修复==== */
  .custom-controls {{ gap: 6px; }}
  .custom-controls > div {{ display: flex; align-items: center; gap: 2px; }}
  .custom-controls button {{
    padding: 0;
    flex: 0 0 auto;
    line-height: 1;
  }}
  .custom-controls .play {{ width: 30px; height: 30px; }}
  .custom-controls .play svg {{ width: 26px; height: 26px; }}
  .custom-controls .pip,
  .custom-controls .fs,
  .custom-controls .loop {{ width: 24px; height: 24px; font-size: 1.15rem; }}
  .custom-controls input[type="range"] {{ flex: 0 0 auto; width: 62%; min-width: 0; }}
  .custom-controls .time {{ flex: 0 0 auto; font-size: 0.78rem; white-space: nowrap; }}

  /* ====[FIX-LAZY] 视频缓冲指示器（移动端首播延迟的感知补偿）==== */
  .v-spinner {{
    position: absolute;
    inset: 0;
    margin: auto;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    border: 3px solid rgba(255,255,255,0.28);
    border-top-color: #fff;
    box-sizing: border-box;
    animation: vspin 0.8s linear infinite;
    pointer-events: none;
    z-index: 11;
  }}
  .v-spinner[hidden] {{ display: none; }}
  @keyframes vspin {{ to {{ transform: rotate(360deg); }} }}
</style>
</head>
<body>
<div class="layout">
  <aside>
    <div class="nav-scroll">
      <h2 style="margin:0 0 16px 0;font-size:1.4rem;">目录导航</h2>
      <input type="text" id="search-box" placeholder="搜索相册…"
             oninput="filterGroups()"
             style="width:100%;padding:10px;border-radius:10px;
                    border:1px solid rgba(0,0,0,0.15);margin-bottom:12px;">
      <button onclick="clearSearch()" style="margin-bottom:12px;">清空搜索</button>
      <div id="grouped-list"></div>
    </div>
    <div class="aside-actions">
      <button onclick="toggleTheme()">切换主题</button>
      <button onclick="showWelcome()">返回首页</button>
    </div>
  </aside>
  <main>
    <section id="welcome">
      <h1>我的私人多媒体博物馆</h1>
      <p style="white-space:pre-line;line-height:2;max-width:900px;font-size:1.15rem;opacity:0.9;">
        2026 物理极限美学 · 终极封神版<br>
        视频/音频缩略图真正1:1正方形<br>
        文件名渐变叠加在底部 · 播放时高亮<br>
        所有细节拉满 · 真正的博物馆级体验
      </p>
    </section>
    <section id="gallery" style="display:none">
      <h3 id="gallery-title" style="margin:0 0 16px 0;font-size:1.5rem;"></h3>
      <input type="range" id="tile-range" min="120" max="320" value="160"
             oninput="document.documentElement.style.setProperty('--tile-size',this.value+'px')"
             style="margin-bottom:16px;width:100%;">
      <div id="load-progress" style="margin-bottom:12px;font-size:0.95rem;color:var(--text);opacity:0.85;"></div>
      <div id="grid" class="grid-wall"></div>
    </section>
  </main>
</div>

<button id="back-to-top">↑</button>

<div id="modal" class="modal" onclick="closeModal(event)">
  <div class="modal-content">
    <button class="modal-close" onclick="closeModal(event)">X</button>
    <button class="modal-rotate" onclick="rotateImage(event)"><span>⟳</span></button>
    <button class="modal-nav modal-prev" onclick="prevImage(event)"></button>
    <button class="modal-nav modal-next" onclick="nextImage(event)"></button>
    <div class="modal-counter" id="modal-counter"></div>
    <img id="modal-img" alt>
  </div>
</div>

<script>
  let allGroups = {{}};

  let currentImages = [],
      currentIndex = -1,
      currentBatch = 0;

  /* [FIX-1] 专门缓存「图片在 currentImages 中的索引」，供模态框左右切换使用，
     避免切到 video/audio 时把非图片塞进 <img> 造成破图 */
  let imageIndexList = [],
      currentImagePos = -1;

  let scale = 1,
      translateX = 0,
      translateY = 0,
      isDragging = false,
      startX, startY;

  const modalImg = document.getElementById("modal-img");

  function $(id){{ return document.getElementById(id); }}

  /* =======Tile 尺寸实时监控器====== */
  const COMPACT_THRESHOLD = 150;
  const tileSizeObserver = new ResizeObserver(entries => {{
    for (const entry of entries) {{
      const tile = entry.target;
      if (!tile.classList.contains('tile')) continue;

      if (entry.contentRect.width < COMPACT_THRESHOLD) {{
        tile.classList.add('compact');
      }} else {{
        tile.classList.remove('compact');
      }}
    }}
  }});

  document.addEventListener("DOMContentLoaded", () => {{
    fetch("groups.json")
      .then(res => res.json())
      .then(data => {{
        allGroups = data;
        renderGroupedList(allGroups);
        document.documentElement.setAttribute(
          "data-theme",
          localStorage.getItem("theme") || "light"
        );
        $("search-box").addEventListener("keydown", (e) => {{
          if (e.key === "Enter") {{
            filterGroups();
          }}
        }});

        // 监听 grid 容器，监控新增的 Tile 节点
        const grid = document.getElementById('grid');
        if (grid) {{
          const gridObserver = new MutationObserver(mutations => {{
            mutations.forEach(mutation => {{
              mutation.addedNodes.forEach(node => {{
                if (node.nodeType === 1 && node.classList && node.classList.contains('tile')) {{
                  tileSizeObserver.observe(node);
                }}
              }});
            }});
          }});
          gridObserver.observe(grid, {{ childList: true }});
        }}
      }})
      .catch(err => console.error("加载 groups.json 出错:", err));
  }});

  let rotation = 0;

  function rotateImage(e) {{
    e.stopPropagation();
    rotation = (rotation + 90) % 360;
    updateTransform();
  }}

  function clearSearch() {{
    $("search-box").value = "";
    /* [FIX-5] 清空搜索时同时清掉「搜索态临时展开」，恢复用户手动展开状态 */
    searchExpanded = new Set();
    renderGroupedList(allGroups);
  }}

  function toggleTheme() {{
    const themes = ["light","dark","blue","green"];
    const cur = document.documentElement.getAttribute("data-theme") || "light";
    const next = themes[(themes.indexOf(cur) + 1) % themes.length];
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("theme", next);
  }}

  function showWelcome() {{
    $("welcome").style.display = "block";
    $("gallery").style.display = "none";
  }}

  function filterGroups() {{
    const query = $("search-box").value.trim().toLowerCase();
    renderGroupedList(allGroups, query);
  }}

  const expandedSet = new Set();

  /* [FIX-5] 搜索时用独立集合，避免污染用户的展开状态 */
  let searchExpanded = new Set();

  function detectRoot(entries) {{
    /* [FIX-4] 显式存在空字符串根键（""）时，它就是根目录本身。
       必须放在最前面判断，否则下面所有分支都会漏掉它。 */
    if (entries.includes("")) return "";
  
    const hasDataKey = entries.includes("data");
    const hasDataPrefix = entries.some(p => p.startsWith("data/"));
    if (hasDataKey || hasDataPrefix) return "data";
  
    const candidates = entries.filter(path =>
      !path.includes("/") &&
      entries.some(other => other.startsWith(`${{path}}/`))
    );
    if (candidates.length === 1) return candidates[0];
    if (candidates.length > 1) {{
      let best = "", bestCount = -1;
      for (const c of candidates) {{
        const cnt = entries.filter(p => p.startsWith(`${{c}}/`)).length;
        if (cnt > bestCount) {{ bestCount = cnt; best = c; }}
      }}
      return best;
    }}
  
    const segLists = entries.map(p => p.split("/"));
    if (segLists.length) {{
      let common = segLists[0].slice(0, -1);
      for (const segs of segLists) {{
        let i = 0;
        while (i < common.length && i < segs.length - 1 && segs[i] === common[i]) i++;
        common = common.slice(0, i);
      }}
      if (common.length) return common.join("/");
    }}
    /* [FIX-4] 找不到根时返回 null（而不是空串），与「根就是空串」区分开 */
    return null;
  }}

  function buildTree(groups) {{
    const entries = Object.keys(groups)
      .sort((a, b) => a.localeCompare(b, "zh-CN"));

    const rootPrefix = detectRoot(entries);

    const rootNode = {{ children: new Map() }};
    let rootFiles = null;

    const ensureChild = (node, seg) => {{
      if (!node.children.has(seg)) {{
        node.children.set(seg, {{ children: new Map() }});
      }}
      return node.children.get(seg);
    }};

    for (const fullPath of entries) {{
      let relativePath = fullPath;
      /* [FIX-4] 用 !== null 判断，允许 rootPrefix 为 "" 的合法根 */
      if (rootPrefix !== null && rootPrefix !== undefined) {{
        if (fullPath === rootPrefix) {{
          rootFiles = {{ fullPath, count: (groups[fullPath] || []).length }};
          continue;
        }} else if (fullPath.startsWith(`${{rootPrefix}}/`)) {{
          relativePath = fullPath.slice(rootPrefix.length + 1);
        }}
      }}

      const segs = relativePath.split("/");

      let node = rootNode;
      let accPath = "";
      for (let i = 0; i < segs.length; i++) {{
        const seg = segs[i];
        accPath = accPath ? `${{accPath}}/${{seg}}` : seg;
        node = ensureChild(node, seg);
        node.relPath = accPath;
        if (i === segs.length - 1) {{
          node.fullPath    = fullPath;
          node.count       = (groups[fullPath] || []).length;
          node.displayName = seg;
        }}
      }}
    }}

    return {{ children: rootNode.children, root: rootPrefix, rootFiles }};
  }}

  function renderNodes(childrenMap) {{
    const ul = document.createElement("ul");
    ul.className = "tree";

    const nodeEntries = [];
    for (const [seg, node] of childrenMap) nodeEntries.push([seg, node]);
    nodeEntries.sort((a, b) => a[0].localeCompare(b[0], "zh-CN"));

    for (const [seg, node] of nodeEntries) {{
      const li = document.createElement("li");
      li.className = "node";

      const hasKids = node.children.size > 0;
      const key = node.relPath || "";
      /* [FIX-5] 展开状态 = 用户手动展开 ∪ 本次搜索临时展开 */
      const isOpen = expandedSet.has(key) || searchExpanded.has(key);
      if (hasKids && isOpen) li.classList.add("open");

      const title = document.createElement("div");
      title.className = "group-title";

      if (hasKids) {{
        const arrow = document.createElement("span");
        arrow.className = "tree-arrow";
        arrow.innerHTML = '<svg viewBox="0 0 10 10"><path d="M2 1 L8 5 L2 9 Z"/></svg>';
        title.appendChild(arrow);
        arrow.addEventListener("click", (e) => {{
          e.stopPropagation();
          /* [FIX-5] 收起时同时清掉搜索态展开，避免「点了不收」 */
          if (expandedSet.has(key) || searchExpanded.has(key)) {{
            expandedSet.delete(key);
            searchExpanded.delete(key);
          }} else {{
            expandedSet.add(key);
          }}
          li.classList.toggle("open");
        }});
      }}

      const span = document.createElement("span");
      span.className = "group-name";
      const label = node.fullPath !== undefined ? node.displayName : seg;
      span.textContent = `${{label}}（${{node.count ?? 0}} 项）`;
      title.appendChild(span);

      if (node.__hit) {{
        span.style.color = "var(--accent)";
        span.style.fontWeight = "800";
      }}

      title.onclick = () => {{
        if (node.fullPath !== undefined) {{
          loadGallery(node.fullPath);
        }}
        if (hasKids) {{
          /* [FIX-5] 同时处理搜索态展开 */
          if (expandedSet.has(key) || searchExpanded.has(key)) {{
            expandedSet.delete(key);
            searchExpanded.delete(key);
          }} else {{
            expandedSet.add(key);
          }}
          li.classList.toggle("open");
        }}
      }};

      li.appendChild(title);

      if (hasKids) {{
        const childUl = renderNodes(node.children);
        childUl.className = "children";
        li.appendChild(childUl);
      }}

      ul.appendChild(li);
    }}

    return ul;
  }}

  function renderGroupedList(groups, query="") {{
    const c = $("grouped-list");
    c.innerHTML = "";

    const normalizedQuery = query.trim().toLowerCase();

    /* [FIX-5] 每次渲染都重置搜索态临时展开集合 */
    searchExpanded = new Set();

    // 建立文件索引，用于支持搜索文件名
    const fileIndex = new Map();
    if (normalizedQuery) {{
      for (const [path, files] of Object.entries(groups)) {{
        if (!files || files.length === 0) continue;
        // 检查该路径下是否有文件名命中搜索词
        // 默认只比对“卡片上实际显示的文字”，因此搜 webp/html/txt 不会整组点亮
        const hasFileHit = files.some(f => {{
          if (!f) return false;
          const rawName = f.name || (f.file ? f.file.split('/').pop() : '') || '';
          if (!rawName) return false;
          const hitTarget = SEARCH_INCLUDE_EXTENSION ? rawName : getItemDisplayName(f);
          return (hitTarget || '').toLowerCase().includes(normalizedQuery);
        }});
        if (hasFileHit) {{
          fileIndex.set(path, true);
        }}
      }}
    }}

    const selfHit = (node, seg) => {{
      const name = (node.displayName || seg || "").toLowerCase();
      const path = (node.relPath || "").toLowerCase();

      // 1. 目录名或目录路径命中
      if (normalizedQuery && (name.includes(normalizedQuery) || path.includes(normalizedQuery))) {{
        return true;
      }}

      // 2. 该目录下的具体文件命中 (通过 fileIndex 检查)
      if (normalizedQuery && node.fullPath && fileIndex.has(node.fullPath)) {{
        return true;
      }}

      return false;
    }};

    function subtreeMatches(node, seg) {{
      if (!normalizedQuery) return true;
      if (selfHit(node, seg)) return true;
      for (const [s, child] of node.children) {{
        if (subtreeMatches(child, s)) return true;
      }}
      return false;
    }}

    function filterTree(node) {{
      const children = new Map();
      for (const [seg, child] of node.children) {{
        if (subtreeMatches(child, seg)) {{
          /* [FIX-5] 写入搜索态集合，不污染 expandedSet */
          if (normalizedQuery && child.relPath) searchExpanded.add(child.relPath);
          children.set(seg, {{
            children: filterTree(child),
            fullPath: child.fullPath,
            count: child.count,
            displayName: child.displayName,
            relPath: child.relPath,
            __hit: !!selfHit(child, seg),
          }});
        }}
      }}
      return children;
    }}

    const {{ children: rootMap, rootFiles }} = buildTree(groups);

    const renderRootChildren = normalizedQuery ? filterTree({{ children: rootMap }}) : rootMap;

    // 根目录文件的搜索逻辑，支持搜索根目录下的文件名
    let showRootFiles = false;
    /* [FIX-13] 记录是否是「根目录名称本身命中」，用于决定是否高亮；
       之前只要根下有任意文件命中就整段高亮，容易误导 */
    let rootNameHit = false;
    if (rootFiles) {{
      if (!normalizedQuery) {{
        showRootFiles = true;
      }} else {{
        rootNameHit = "根目录".includes(normalizedQuery) ||
                      (rootFiles.fullPath || "").toLowerCase().includes(normalizedQuery);
        const rootFileHit = fileIndex.has(rootFiles.fullPath);
        showRootFiles = rootNameHit || rootFileHit;
      }}
    }}

    if (showRootFiles) {{
      const rootLi = document.createElement("li");
      rootLi.className = "node";
      const rootTitle = document.createElement("div");
      rootTitle.className = "group-title";
      const rootSpan = document.createElement("span");
      rootSpan.className = "group-name";
      /* 修改根目录显示名称 */
      rootSpan.textContent = `根目录（${{rootFiles.count}} 项）`;
      rootSpan.style.marginLeft = "0";

      /* [FIX-13] 仅当「根目录」文字本身命中时才高亮 */
      if (normalizedQuery && rootNameHit) {{
        rootSpan.style.color = "var(--accent)";
        rootSpan.style.fontWeight = "800";
      }}

      rootTitle.appendChild(rootSpan);
      rootTitle.onclick = () => loadGallery(rootFiles.fullPath);
      rootLi.appendChild(rootTitle);

      const ul = document.createElement("ul");
      ul.className = "tree";
      ul.appendChild(rootLi);
      ul.appendChild(renderNodes(renderRootChildren));
      c.appendChild(ul);
    }} else {{
      c.appendChild(renderNodes(renderRootChildren));
    }}
  }}

  /* [FIX-12] 现在由 Python 参数 batch_size 注入 */
  const BATCH_SIZE = {batch_size};

  let isLoading = false;

  /* ==========================================
     [FIX-LAZY] 视频视口预热 —— 修复移动端首次播放延迟
     原方案绑 mouseenter：触屏要等 click 前几毫秒才补发，
     等于「点了才开始下 metadata」，延迟就是完整的一次网络往返。
     改为进入视口即注入 src，滚到哪预热到哪，触屏/鼠标一致。
     rootMargin 400px ≈ 提前一屏，停下即可点、点了就播。
     ========================================== */
  function warmVideo(media, level) {{
    if (!media || media.tagName !== "VIDEO") return;
    if (media.dataset.loaded === "true") return;
    const src = media.dataset.file;
    if (!src) return;

    media.dataset.loaded = "true";
    media.preload = level || "metadata";
    media.src = src;

    /* 预加载阶段失败时复位，避免该瓦片永久失效 */
    media.addEventListener("error", () => {{
      media.dataset.loaded = "false";
    }}, {{ once: true }});
  }}

  const preloadObserver = ("IntersectionObserver" in window)
    ? new IntersectionObserver((entries) => {{
        entries.forEach((entry) => {{
          if (!entry.isIntersecting) return;
          preloadObserver.unobserve(entry.target);   /* 只预热一次 */
          warmVideo(entry.target.querySelector("video"), "metadata");
        }});
      }}, {{ root: null, rootMargin: "400px 0px", threshold: 0.01 }})
    : null;

  function attachScrollListener() {{
    const grid = $("grid");

    const checkAndLoad = () => {{
      const nearWindowBottom =
        window.innerHeight + window.scrollY >=
        document.documentElement.scrollHeight - 200;

      const nearGridBottom =
        grid &&
        grid.scrollTop + grid.clientHeight >= grid.scrollHeight - 50;

      const hasMore = currentBatch * BATCH_SIZE < currentImages.length;

      if ((nearWindowBottom || nearGridBottom) && hasMore && !isLoading) {{
        loadNextBatch();
      }}
    }};

    window.onscroll = checkAndLoad;
    if (grid) grid.onscroll = checkAndLoad;
  }}

  function loadGallery(name) {{
    currentImages = allGroups[name] || [];
    currentBatch = 0;
    isLoading = false;

    /* [FIX-1] 重建图片索引，供模态框左右切换使用 */
    imageIndexList = [];
    for (let i = 0; i < currentImages.length; i++) {{
      if (currentImages[i] && currentImages[i].type === "image") imageIndexList.push(i);
    }}
    currentImagePos = -1;

    $("welcome").style.display = "none";
    $("gallery").style.display = "block";
    $("gallery-title").textContent = `相册：${{name}}（${{currentImages.length}} 项）`;
    clearGrid();

    loadNextBatch();
    window.scrollTo(0, 0);

    requestAnimationFrame(() => {{
      const docHeight = document.documentElement.scrollHeight;
      const winHeight = window.innerHeight;
      if (docHeight <= winHeight && currentBatch * BATCH_SIZE < currentImages.length) {{
        loadNextBatch();
      }}
    }});

    attachScrollListener();
  }}

  function loadNextBatch() {{
    /* 注意：本函数全程同步执行，isLoading 只是形式上的防重入标记，
       同步循环下不会真正并发，可安全保留 */
    if (isLoading) return;
    if (currentBatch * BATCH_SIZE >= currentImages.length) return;

    isLoading = true;

    const start = currentBatch * BATCH_SIZE;
    const end = Math.min(start + BATCH_SIZE, currentImages.length);
    const frag = document.createDocumentFragment();
    for (let i = start; i < end; i++) frag.appendChild(renderTile(currentImages[i], i));
    $("grid").appendChild(frag);
    currentBatch++;

    const progressEl = $("load-progress");
    if (progressEl) {{
      const loaded = Math.min(currentBatch * BATCH_SIZE, currentImages.length);
      progressEl.textContent = `已加载 ${{loaded}} / 共 ${{currentImages.length}} 项`;

      if (loaded >= currentImages.length) {{
        progressEl.classList.add("complete");
        setTimeout(() => progressEl.classList.remove("complete"), 3000);
      }}
    }}

    isLoading = false;
  }}

  // ==========================================
  // 扩展名总开关：true = 显示扩展名，false = 隐藏扩展名
  // 图片 / 视频 / 音频 / html / pdf / txt / md 全部受它控制
  // ==========================================
  const SHOW_EXTENSION = false;

  // ==========================================
  // 搜索是否也匹配扩展名：
  //   false = 只搜卡片上实际显示的文字（推荐，搜 webp/html/txt 不再命中）
  //   true  = 连同原始扩展名一起匹配（按类型筛文件时有用）
  // ==========================================
  const SEARCH_INCLUDE_EXTENSION = false;

  /* [FIX-6] 去掉最后一层扩展名（图片、视频、音频通用）
     改进：只有当「后缀是 1~5 位字母数字且至少含一个字母」时才视为扩展名，
     避免 v1.2 / 会议纪要.2024 / note. 这类名字被误截 */
  function stripExt(name) {{
    if (SHOW_EXTENSION) return name;
    if (typeof name !== "string") return "";
    const i = name.lastIndexOf(".");
    if (i <= 0 || i === name.length - 1) return name;
    const ext = name.slice(i + 1);
    if (!/^[A-Za-z0-9]{{1,5}}$/.test(ext)) return name;
    if (!/[A-Za-z]/.test(ext)) return name;
    return name.slice(0, i);
  }}

  function stripExtension(name, ext) {{
      if (SHOW_EXTENSION) return name;
      const regex = new RegExp("\\." + ext + "$", "i");
      return name.replace(regex, "");
  }}

  /* [FIX-8] 文本类可能带多层后缀（a.txt.log），一次去掉所有已知文本后缀 */
  function stripTextExt(name) {{
    if (SHOW_EXTENSION) return name;
    if (typeof name !== "string") return "";
    /* return name.replace(/(\.(?:txt|log))+$/i, ""); */
    /* 新增conf and json等的支持 */
    return name.replace(/(\.(?:txt|log|conf|cfg|ini|json|ya?ml|toml|properties))+$/i, "");
  }}

  // 取与卡片底部文字完全一致的字符串（供搜索使用）
  function getItemDisplayName(item) {{
    if (!item) return "";
    const raw = item.name || (item.file ? item.file.split("/").pop() : "");
    if (!raw) return "";
    switch (item.type) {{
      case "html":     return stripExtension(raw, "html");
      case "pdf":      return stripExtension(raw, "pdf");
      case "markdown": return stripExtension(raw, "md");
      /* [FIX-8] 与 renderTextTile 保持一致 */
      case "text":     return stripTextExt(raw);
      default:         return stripExt(raw);
    }}
  }}

  /* [FIX-7] 安全地把 URL 写入背景图，避免文件名里的引号/括号破坏样式 */
  function setBackgroundImage(el, url) {{
    el.style.backgroundImage = `url(${{JSON.stringify(url || "")}})`;
    el.style.backgroundSize = "cover";
    el.style.backgroundPosition = "center";
    el.style.backgroundRepeat = "no-repeat";
  }}

  function renderHtmlTile(item, idx) {{
    const tile = document.createElement("div");
    tile.className = "tile";
    tile.style.cursor = "pointer";

    const wrapper = document.createElement("div");
    wrapper.className = "video-wrapper";

    const bgUrl = item.poster || item.thumb || "icons/html_poster.png";
    const bg = document.createElement("div");
    bg.style.cssText = `
      position:absolute;inset:0;
      border-radius:8px;
      filter:blur(2px) brightness(0.78);
      transition:filter .4s;
    `;
    /* [FIX-7] 背景图改用带转义的方式设置 */
    setBackgroundImage(bg, bgUrl);
    wrapper.appendChild(bg);

    const overlay = document.createElement("div");
    overlay.className = "overlay";
    overlay.innerHTML = `
      <svg aria-hidden="true" style="width:64px;height:64px;opacity:0.94;" viewBox="0 0 24 24" fill="currentColor">
        <path d="M3 3h18l-1.5 18-7.5 2-7.5-2L3 3zm5.5 6l.3 3h6.4l-.4 4-2.8.9-2.8-.9-.2-2h-2.5l.4 4.5 5.1 1.7 5.1-1.7.7-8.5H8.5z"/>
      </svg>
    `;
    wrapper.appendChild(overlay);

    wrapper.addEventListener("mouseenter", () => bg.style.filter = "blur(1px) brightness(0.92)");
    wrapper.addEventListener("mouseleave", () => bg.style.filter = "blur(2px) brightness(0.78)");

    wrapper.onclick = (e) => {{
      e.stopPropagation();
      window.open(item.file, "_blank");
    }};

    const filename = document.createElement("div");
    filename.className = "filename";
    const span = document.createElement("span");
    span.textContent = stripExtension(item.name || item.file.split("/").pop(), "html");
    filename.appendChild(span);
    wrapper.appendChild(filename);
    applyFilenameEffect(filename);

    tile.appendChild(wrapper);
    return tile;
  }}

  function renderPdfTile(item, idx) {{
    const tile = document.createElement("div");
    tile.className = "tile";
    tile.style.cursor = "pointer";

    const wrapper = document.createElement("div");
    wrapper.className = "video-wrapper";

    const bgUrl = item.poster || item.thumb || "icons/pdf_poster.png";
    const bg = document.createElement("div");
    bg.style.cssText = `
      position:absolute;inset:0;
      border-radius:8px;
      filter:blur(2px) brightness(0.78);
      transition:filter .4s;
    `;
    setBackgroundImage(bg, bgUrl);
    wrapper.appendChild(bg);

    const overlay = document.createElement("div");
    overlay.className = "overlay";
    overlay.innerHTML = `
      <svg aria-hidden="true" style="width:64px;height:64px;opacity:0.94;" viewBox="0 0 24 24" fill="currentColor">
        <path d="M6 2h9l5 5v15a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z"/>
      </svg>
    `;
    wrapper.appendChild(overlay);

    wrapper.addEventListener("mouseenter", () => bg.style.filter = "blur(1px) brightness(0.92)");
    wrapper.addEventListener("mouseleave", () => bg.style.filter = "blur(2px) brightness(0.78)");

    wrapper.onclick = (e) => {{
      e.stopPropagation();
      window.open(`./pdf.html?file=${{encodeURIComponent(item.file)}}`, "_blank");
    }};

    const filename = document.createElement("div");
    filename.className = "filename";
    const span = document.createElement("span");
    span.textContent = stripExtension(item.name || item.file.split("/").pop(), "pdf");
    filename.appendChild(span);
    wrapper.appendChild(filename);
    applyFilenameEffect(filename);

    tile.appendChild(wrapper);
    return tile;
  }}

  function renderTextTile(item, idx) {{
    const tile = document.createElement("div");
    tile.className = "tile";
    tile.style.cursor = "pointer";

    const wrapper = document.createElement("div");
    wrapper.className = "video-wrapper";

    const bgUrl = item.poster || item.thumb || "icons/txt_poster.png";
    const bg = document.createElement("div");
    bg.style.cssText = `
      position:absolute;inset:0;
      border-radius:8px;
      filter:blur(2px) brightness(0.78);
      transition:filter .4s;
    `;
    setBackgroundImage(bg, bgUrl);
    wrapper.appendChild(bg);

    const overlay = document.createElement("div");
    overlay.className = "overlay";
    overlay.innerHTML = `
      <svg aria-hidden="true" style="width:64px;height:64px;opacity:0.94;" viewBox="0 0 24 24" fill="currentColor">
        <path d="M3 3h18v18H3V3zm2 2v14h14V5H5zm4 3h6v2H9V8zm0 4h6v2H9v-2z"/>
      </svg>
    `;
    wrapper.appendChild(overlay);

    wrapper.addEventListener("mouseenter", () => bg.style.filter = "blur(1px) brightness(0.92)");
    wrapper.addEventListener("mouseleave", () => bg.style.filter = "blur(2px) brightness(0.78)");

    wrapper.onclick = (e) => {{
      e.stopPropagation();
      window.open(`./text.html?file=${{encodeURIComponent(item.file)}}`, "_blank");
    }};

    const filename = document.createElement("div");
    filename.className = "filename";
    const span = document.createElement("span");
    const rawName = item.name || item.file.split("/").pop();
    /* [FIX-8] 多层文本后缀一次去干净（note.txt.log -> note） */
    const displayName = stripTextExt(rawName);
    span.textContent = displayName;
    filename.appendChild(span);
    wrapper.appendChild(filename);
    applyFilenameEffect(filename);

    tile.appendChild(wrapper);
    return tile;
  }}

  function renderMarkdownTile(item, idx) {{
    const tile = document.createElement("div");
    tile.className = "tile";
    tile.style.cursor = "pointer";

    const wrapper = document.createElement("div");
    wrapper.className = "video-wrapper";

    const bgUrl = item.poster || item.thumb || "icons/md_poster.png";
    const bg = document.createElement("div");
    bg.style.cssText = `
      position:absolute;inset:0;
      border-radius:8px;
      filter:blur(2px) brightness(0.78);
      transition:filter .4s;
    `;
    setBackgroundImage(bg, bgUrl);
    wrapper.appendChild(bg);

    const overlay = document.createElement("div");
    overlay.className = "overlay";
    overlay.innerHTML = `
      <svg aria-hidden="true" style="width:64px;height:64px;opacity:0.94;" viewBox="0 0 24 24" fill="currentColor">
        <path d="M14,2H6A2,2 0 0,0 4,4V20A2,2 0 0,0 6,22H18A2,2 0 0,0 20,20V8L14,2M18,20H6V4H13V9H18V20Z"/>
      </svg>
    `;
    wrapper.appendChild(overlay);

    wrapper.addEventListener("mouseenter", () => bg.style.filter = "blur(1px) brightness(0.92)");
    wrapper.addEventListener("mouseleave", () => bg.style.filter = "blur(2px) brightness(0.78)");

    wrapper.onclick = (e) => {{
      e.stopPropagation();
      window.open(`./markdown.html?file=${{encodeURIComponent(item.file)}}`, "_blank");
    }};

    const filename = document.createElement("div");
    filename.className = "filename";
    const span = document.createElement("span");
    span.textContent = stripExtension(item.name || item.file.split("/").pop(), "md");
    filename.appendChild(span);
    wrapper.appendChild(filename);
    applyFilenameEffect(filename);

    tile.appendChild(wrapper);
    return tile;
  }}

  let resizeTimer;
  const filenameObserver = new ResizeObserver(entries => {{
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {{
      for (const entry of entries) {{
        const container = entry.target;
        const span = container.querySelector("span");
        if (!span) continue;

        const needScroll = span.scrollWidth > container.clientWidth + 1;

        if (needScroll) {{
          span.classList.add("scroll");
          span.classList.remove("no-scroll");
        }} else {{
          span.classList.add("no-scroll");
          span.classList.remove("scroll");
        }}
      }}
    }}, 50);
  }});

  function applyFilenameEffect(container) {{
    filenameObserver.observe(container);
  }}

  function removeFilenameEffect(container) {{
    filenameObserver.unobserve(container);
  }}

  function clearGrid() {{
    const grid = document.getElementById("grid");
    if (!grid) return;

    /* [FIX-10] 切相册时先把正在播放的媒体停掉并清空引用，
       否则 currentPlaying 会指向已脱离 DOM 的节点，造成状态脏 */
    if (currentPlaying) {{
      const m = currentPlaying.querySelector("video, audio");
      if (m && !m.paused) {{
        try {{ m.pause(); }} catch (_) {{}}
      }}
    }}
    currentPlaying = null;

    const tiles = grid.querySelectorAll(".tile");

    tiles.forEach(tile => {{
      const filename = tile.querySelector(".filename");
      if (filename) removeFilenameEffect(filename);
      tileSizeObserver.unobserve(tile);
      /* [FIX-LAZY] 同步解除预热观察，避免切相册后 IO 仍持有已移除节点 */
      if (preloadObserver) {{
        const vw = tile.querySelector(".video-wrapper");
        if (vw) preloadObserver.unobserve(vw);
      }}
      tile.remove();
    }});
    grid.innerHTML = "";
  }}

  document.addEventListener("click", e => {{
    const img = e.target.closest(".tile-img");
    if (!img) return;
    const tile = img.closest(".tile");
    if (!tile) return;
    const idx = tile.dataset.idx ? parseInt(tile.dataset.idx) : Array.from($("grid").children).indexOf(tile);
    if (idx !== -1 && currentImages[idx]?.type === "image") {{
      e.preventDefault();
      openModal(idx);
    }}
  }});

  function renderTile(item, idx) {{
    const tile = document.createElement("div");
    tile.className = "tile";
    tile.dataset.idx = idx;

    if (!item || !item.file) {{
      const div = document.createElement("div");
      div.className = "tile-fallback";
      div.textContent = (item && item.type) || "unknown";
      tile.appendChild(div);
      return tile;
    }}

    const getDisplayName = (it) => {{
      const raw = it.name || (it.file ? it.file.split("/").pop() : "") || "";
      return stripExt(raw);
    }};

    const createFilename = (name) => {{
      const filename = document.createElement("div");
      filename.className = "filename";
      const span = document.createElement("span");
      span.textContent = name;
      filename.appendChild(span);
      applyFilenameEffect(filename);
      return filename;
    }};

    if (item.type === "image") {{
      const wrapper = document.createElement("div");
      wrapper.className = "image-wrapper";
      wrapper.tabIndex = 0;
      wrapper.setAttribute("aria-label", getDisplayName(item));

      const img = document.createElement("img");
      img.loading = "lazy";
      img.src = item.thumb || item.file;
      img.className = "tile-img";
      img.alt = getDisplayName(item);
      wrapper.appendChild(img);

      const filename = createFilename(getDisplayName(item));
      wrapper.appendChild(filename);

      tile.appendChild(wrapper);
      return tile;
    }}

    else if (item.type === "video" || item.type === "audio") {{
      const wrapper = document.createElement("div");
      wrapper.className = item.type === "video" ? "video-wrapper" : "audio-wrapper";
      wrapper.tabIndex = 0;
      wrapper.setAttribute("aria-label", getDisplayName(item));

      if (item.type === "audio") {{
        const thumb = document.createElement("div");
        thumb.className = "thumb";
        /* [FIX-7] 拆分 cssText，避免 URL 拼进 url("...") 时未转义 */
        thumb.style.position = "absolute";
        thumb.style.inset = "0";
        thumb.style.borderRadius = "8px";
        setBackgroundImage(thumb, item.poster || "./icons/audio_demo.png");
        wrapper.appendChild(thumb);

        const audioOverlay = document.createElement("div");
        audioOverlay.className = "overlay";
        audioOverlay.innerHTML = `
          <svg style="width:72px;height:72px;opacity:0.92;" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 3v10.55A4 4 0 0 0 10 13a4 4 0 1 0 4 4V7h4V3h-6z"/>
          </svg>`;
        wrapper.appendChild(audioOverlay);
      }}

      if (item.type === "video") {{
        const videoOverlay = document.createElement("div");
        videoOverlay.className = "overlay";
        videoOverlay.innerHTML = `
          <svg style="width:76px;height:76px;opacity:0.90;" viewBox="0 0 24 24" fill="currentColor">
            <path d="M8 5v14l11-7z"/>
          </svg>`;
        wrapper.appendChild(videoOverlay);
      }}

      /* const media = document.createElement(item.type);
      media.src = item.file;
      media.preload = item.type === "video" ? "metadata" : "none";
      if (item.type === "video") {{
        media.poster = item.poster || "./icons/video_demo.png";
        media.controls = false;
      }} */

      /* 边缓存边播放替换部分代码，已注释掉上面的类似代码 */
      const media = document.createElement(item.type);
      if (item.type === "video") {{
        media.preload = "none";
        media.poster = item.poster || "./icons/video_demo.png";
        media.controls = false;
        media.dataset.file = item.file;
        media.dataset.loaded = "false";
      }} else {{
        media.preload = "none";
        media.src = item.file;
      }}

      const player = createPlayer(item.type, media, wrapper);
      wrapper.appendChild(media);
      wrapper.appendChild(player);
      wrapper.appendChild(createFilename(getDisplayName(item)));

      /* [FIX-LAZY] 原 mouseenter 预热在移动端无效（补发时机已晚于点击），
         改为 IntersectionObserver：瓦片进入视口即预热 metadata。 */
      if (item.type === "video") {{
        if (preloadObserver) {{
          preloadObserver.observe(wrapper);
        }} else {{
          /* 兜底：不支持 IntersectionObserver 的旧浏览器，退回悬停预热 */
          wrapper.addEventListener("mouseenter", () => warmVideo(media, "metadata"));
        }}
      }}

      tile.appendChild(wrapper);
      return tile;
    }}

    else if (item.type === "markdown") return renderMarkdownTile(item, idx);
    else if (item.type === "text")     return renderTextTile(item, idx);
    else if (item.type === "pdf")      return renderPdfTile(item, idx);
    else if (item.type === "html")     return renderHtmlTile(item, idx);

    else {{
      const div = document.createElement("div");
      div.className = "tile-fallback";
      div.textContent = item.type || "unknown";
      tile.appendChild(div);
      return tile;
    }}
  }}

  let currentPlaying = null;

  function resetCover(media) {{
    media.style.background = "#000";
    media.style.objectFit = "";
  }}

  function stopOtherPlayers(wrapper) {{
    if (currentPlaying && currentPlaying !== wrapper) {{
      currentPlaying.classList.remove("playing");
      const otherMedia = currentPlaying.querySelector("video, audio");
      if (otherMedia && !otherMedia.paused) otherMedia.pause();
      const otherBtn = currentPlaying.querySelector(".play");
      if (otherBtn) {{
        const pi = otherBtn.querySelector(".play-icon");
        const qi = otherBtn.querySelector(".pause-icon");
        if (pi) pi.style.display = "block";
        if (qi) qi.style.display = "none";
        otherBtn.title = "播放";
      }}
      if (otherMedia?.tagName === "VIDEO") resetCover(otherMedia);
    }}
  }}

  function createPlayer(type, media, wrapper) {{
    const player = document.createElement("div");
    player.className = "custom-player";

    player.innerHTML = type === "video" ? `
      <div class="custom-controls">
        <button class="play" aria-label="播放或暂停">
          <svg class="play-icon" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>
          <svg class="pause-icon" viewBox="0 0 24 24"><path d="M6 19h4V5H6zm8-14v14h4V5z"/></svg>
        </button>
        <input type="range" class="progress" min="0" max="100" value="0" aria-label="播放进度">
        <span class="time" aria-live="off">0:00 / 0:00</span>
        <div>
          <button class="pip" title="画中画" aria-label="画中画">▣</button>
          <button class="fs" title="全屏" aria-label="全屏">⛶</button>
          <button class="loop" title="循环" aria-label="循环">⟲</button>
        </div>
      </div>` : `
      <div class="custom-controls">
        <button class="play" aria-label="播放或暂停">
          <svg class="play-icon" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>
          <svg class="pause-icon" viewBox="0 0 24 24"><path d="M6 19h4V5H6zm8-14v14h4V5z"/></svg>
        </button>
        <input type="range" class="progress" min="0" max="100" value="0" aria-label="播放进度">
        <span class="time" aria-live="off">0:00 / 0:00</span>
        <div><button class="loop" title="循环" aria-label="循环">⟲</button></div>
      </div>`;

    const playBtn   = player.querySelector(".play");
    playBtn.title = "播放";
    const playIcon  = player.querySelector(".play-icon");
    const pauseIcon = player.querySelector(".pause-icon");
    const progress  = player.querySelector(".progress");
    const timeLabel = player.querySelector(".time");
    const loopBtn   = player.querySelector(".loop");

    /* ====[FIX-LAZY] 缓冲转圈：让用户看到「在加载」而不是「卡住」==== */
    let spinner = null;
    if (type === "video") {{
      spinner = document.createElement("div");
      spinner.className = "v-spinner";
      spinner.hidden = true;
      wrapper.appendChild(spinner);
    }}
    const showSpinner = () => {{ if (spinner) spinner.hidden = false; }};
    const hideSpinner = () => {{ if (spinner) spinner.hidden = true; }};

    media.addEventListener("waiting",  showSpinner);
    media.addEventListener("seeking",  showSpinner);
    media.addEventListener("playing",  hideSpinner);
    media.addEventListener("canplay",  hideSpinner);
    media.addEventListener("pause",    hideSpinner);
    media.addEventListener("ended",    hideSpinner);
    media.addEventListener("error",    hideSpinner);

    /* const togglePlay = () => {{
      stopOtherPlayers(wrapper);

      if (media.paused) {{
        const playPromise = media.play();
        if (playPromise && playPromise.catch) {{
          playPromise.catch(err => {{
            console.error("⚠ 播放失败：", err, media.src);

            if (currentPlaying === wrapper) {{
              wrapper.classList.remove("playing");
              playIcon.style.display = "block";
              pauseIcon.style.display = "none";
              playBtn.title = "播放";
              currentPlaying = null;

              if (media.tagName === "VIDEO") resetCover(media);
            }}
          }});
        }}

        wrapper.classList.add("playing");
        playIcon.style.display  = "none";
        pauseIcon.style.display = "block";
        playBtn.title = "暂停";
        currentPlaying = wrapper;

        if (media.tagName === "VIDEO") {{
          media.style.objectFit = "contain";
          media.style.background = "#000";
        }}
      }} else {{
        media.pause();
        wrapper.classList.remove("playing");
        playIcon.style.display  = "block";
        pauseIcon.style.display = "none";
        playBtn.title = "播放";
        currentPlaying = null;
        if (media.tagName === "VIDEO") resetCover(media);
      }}
    }}; */

    /* 边缓存边播放 + 视口预热，已注释掉上面的旧版本 */
    const togglePlay = () => {{
      stopOtherPlayers(wrapper);

      if (media.paused) {{
        if (media.tagName === "VIDEO") {{
          /* [FIX-LAZY] 统一由 warmVideo 注入，避免两处逻辑漂移。
             未预热过时在此注入后立刻 play()，仍是同步链，保留用户手势。 */
          warmVideo(media, "auto");
          media.preload = "auto";
        }}

        const playPromise = media.play();
        if (playPromise && playPromise.catch) {{
          playPromise.catch(err => {{
            console.error("⚠ 播放失败：", err, media.src);

            /* [FIX-LAZY] 网络/解码类失败允许重试；手势类失败不复位，避免白下载一次 */
            if (media.tagName === "VIDEO" && err && err.name !== "NotAllowedError") {{
              media.dataset.loaded = "false";
            }}
            hideSpinner();

            if (currentPlaying === wrapper) {{
              wrapper.classList.remove("playing");
              playIcon.style.display = "block";
              pauseIcon.style.display = "none";
              playBtn.title = "播放";
              currentPlaying = null;

              if (media.tagName === "VIDEO") resetCover(media);
            }}
          }});
        }}

        wrapper.classList.add("playing");
        playIcon.style.display  = "none";
        pauseIcon.style.display = "block";
        playBtn.title = "暂停";
        currentPlaying = wrapper;

        if (media.tagName === "VIDEO") {{
          media.style.objectFit = "contain";
          media.style.background = "#000";
          /* 已缓冲够就不显示，避免正常播放时闪一下 */
          if (media.readyState < 3) showSpinner();
        }}
      }} else {{
        media.pause();
        wrapper.classList.remove("playing");
        playIcon.style.display  = "block";
        pauseIcon.style.display = "none";
        playBtn.title = "播放";
        currentPlaying = null;
        if (media.tagName === "VIDEO") resetCover(media);
      }}
    }};

    playBtn.onclick = togglePlay;

    if (loopBtn) {{
      loopBtn.addEventListener("click", () => {{
        media.loop = !media.loop;
        loopBtn.style.color = media.loop ? "var(--accent)" : "#fff";
        loopBtn.title = media.loop ? "循环播放中" : "循环已关闭";
      }});
    }}

    let isSeeking = false;

    progress.addEventListener("pointerdown", () => {{ isSeeking = true; }});
    progress.addEventListener("pointerup",   () => {{ isSeeking = false; }});
    progress.addEventListener("pointercancel", () => {{ isSeeking = false; }});
    progress.addEventListener("change", () => {{ isSeeking = false; }});

    media.addEventListener("timeupdate", () => {{
      if (isSeeking) return;
      const p = media.duration ? (media.currentTime / media.duration) * 100 : 0;
      progress.value = p;
      timeLabel.textContent = formatTime(media.currentTime) + " / " + formatTime(media.duration);
    }});

    progress.addEventListener("input", () => {{
      isSeeking = true;
      const p = progress.value;
      if (!isNaN(media.duration) && media.duration > 0) {{
        media.currentTime = (p / 100) * media.duration;
      }}
    }});

    media.addEventListener("ended", () => {{
      wrapper.classList.remove("playing");
      playIcon.style.display  = "block";
      pauseIcon.style.display = "none";
      playBtn.title = "播放";
      currentPlaying = null;
      if (media.tagName === "VIDEO") resetCover(media);
    }});

    if (type === "video") {{
      /* [FIX-9] 全屏/画中画：浏览器不支持或用户手势不足时捕获异常，避免 unhandled rejection */
      player.querySelector(".pip")?.addEventListener("click", () => {{
        if (document.pictureInPictureEnabled && typeof media.requestPictureInPicture === "function") {{
          const p = media.requestPictureInPicture();
          if (p && p.catch) p.catch(() => {{}});
        }}
      }});
      player.querySelector(".fs")?.addEventListener("click", () => {{
        if (typeof media.requestFullscreen === "function") {{
          const p = media.requestFullscreen();
          if (p && p.catch) p.catch(() => {{}});
        }}
      }});
      media.addEventListener("leavepictureinpicture", () => resetCover(media));
    }}

    return player;
  }}

  function formatTime(sec) {{
    if (!Number.isFinite(sec) || sec < 0) return "0:00";

    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${{m}}:${{s.toString().padStart(2,"0")}}`;
  }}

  /* [FIX-3] 变换顺序改为 translate → scale → rotate，
     这样拖动位移是真实的屏幕像素，不会再被 scale 二次放大 */
  function updateTransform() {{
    modalImg.style.transform =
      `translate(${{translateX}}px, ${{translateY}}px) scale(${{scale}}) rotate(${{rotation}}deg)`;
  }}

  modalImg.addEventListener("wheel", e => {{
    if (!$("modal").classList.contains("open")) return;
    e.preventDefault();
    scale = Math.min(Math.max(0.5, scale * (e.deltaY > 0 ? 0.9 : 1.11)), 10);
    updateTransform();
  }});

  modalImg.addEventListener("mousedown", e => {{
    if (scale === 1 || e.button !== 0) return;
    isDragging = true;
    startX = e.clientX - translateX;
    startY = e.clientY - translateY;
    modalImg.style.cursor = "grabbing";
    modalImg.style.willChange = "transform";
  }});

  document.addEventListener("mouseup", () => {{
    isDragging = false;
    modalImg.style.cursor = scale > 1 ? "grab" : "default";
    modalImg.style.willChange = "auto";
  }});

  document.addEventListener("fullscreenchange", () => {{
    const wrapper = currentPlaying;
    if (!document.fullscreenElement && wrapper) {{
      const media = wrapper.querySelector("video");
      if (media) resetCover(media);
    }}
  }});

  document.addEventListener("mousemove", e => {{
    if (!isDragging) return;
    translateX = e.clientX - startX;
    translateY = e.clientY - startY;
    requestAnimationFrame(updateTransform);
  }});

  modalImg.addEventListener("touchmove", e => {{
    if (scale > 1) e.preventDefault();
  }}, {{ passive: false }});

  window.addEventListener("scroll", () => {{
    $("back-to-top").style.display = window.scrollY > 300 ? "block" : "none";
  }});
  $("back-to-top").addEventListener("click", () => {{
    window.scrollTo({{ top: 0, behavior: "smooth" }});
  }});

  modalImg.addEventListener("dblclick", resetTransform);

  function openModal(i) {{
    /* [FIX-1] 只对图片打开模态框，杜绝把视频塞进 <img> */
    if (!currentImages[i] || currentImages[i].type !== "image") return;

    currentIndex = i;
    currentImagePos = imageIndexList.indexOf(i);

    modalImg.src = currentImages[i].file;
    $("modal").classList.add("open");
    document.body.style.overflow = "hidden";

    /* [FIX-1] 计数按「图片序列」而不是整个相册，避免显示 3/50 这种误导 */
    $("modal-counter").textContent = imageIndexList.length > 1
      ? `${{currentImagePos + 1}} / ${{imageIndexList.length}}`
      : "";

    /* [FIX-2] 切图时重置缩放与位移，避免上一张的放大/偏移带到下一张 */
    rotation = 0;
    scale = 1;
    translateX = 0;
    translateY = 0;
    modalImg.style.cursor = "default";
    updateTransform();
  }}

  function resetTransform() {{
    scale = 1; translateX = 0; translateY = 0; rotation = 0;
    modalImg.style.cursor = "default";
    updateTransform();
  }}

  function closeModal(e) {{
    if (e) e.stopPropagation();
    if (!e || e.target.id === "modal" || (e.target.classList && e.target.classList.contains("modal-close"))) {{
      $("modal").classList.remove("open");
      /* [FIX-11] 用 removeAttribute 而不是 src=""，避免额外发一次页面请求 */
      modalImg.removeAttribute("src");
      resetTransform();
      document.body.style.overflow = "";
    }}
  }}

  function changeImage(e, step) {{
    e.stopPropagation();
    /* [FIX-1] 只在图片序列内移动，不再按整个相册索引瞎走 */
    if (!imageIndexList.length) return;
    const pos = currentImagePos + step;
    if (pos >= 0 && pos < imageIndexList.length) {{
      openModal(imageIndexList[pos]);
    }}
  }}
  function prevImage(e) {{ changeImage(e, -1); }}
  function nextImage(e) {{ changeImage(e, 1); }}

  document.addEventListener("keydown", e => {{
    if (e.target.tagName === "INPUT") return;
    if (!$("modal").classList.contains("open")) return;
    if (e.key === "Escape") closeModal(e);
    if (e.key === "ArrowLeft") {{ e.preventDefault(); prevImage(e); }}
    if (e.key === "ArrowRight") {{ e.preventDefault(); nextImage(e); }}
    if (e.key === "ArrowUp") {{ e.preventDefault(); scale = Math.min(scale * 1.1, 10); updateTransform(); }}
    if (e.key === "ArrowDown") {{ e.preventDefault(); scale = Math.max(scale * 0.9, 0.5); updateTransform(); }}
    if (e.key.toLowerCase() === "r") {{ e.preventDefault(); resetTransform(); }}
  }});
</script>
</body>
</html>
"""
