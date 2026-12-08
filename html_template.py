# html_template_mvp.py —— 2026 物理极限美学（统一 1:1 预览框 + 图片文件名同风格）
import json


def generate_html(batch_size=30):
  return rf"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8">
<title>我的私人多媒体博物馆</title>
<link rel="icon" href="./icons/favicon.ico" type="image/x-icon">
<link rel="shortcut icon" href="./icons/favicon.ico" type="image/x-icon">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  /* ===== 本地 Preflight：等价替换 Tailwind Play CDN 的运行时 reset ===== */
  *,::before,::after {{box-sizing:border-box;border-width:0;border-style:solid;border-color:#e5e7eb;}}
  html {{line-height:1.5;-webkit-text-size-adjust:100%;-moz-tab-size:4;tab-size:4;}}
  body {{line-height:inherit;}}
  h1,h2,h3,h4,h5,h6 {{font-size:inherit;font-weight:inherit;}}
  blockquote,dl,dd,h1,h2,h3,h4,h5,h6,hr,figure,p,pre {{margin:0;}}
  ol,ul,menu {{list-style:none;margin:0;padding:0;}}
  a {{color:inherit;text-decoration:inherit;}}
  b,strong {{font-weight:bolder;}}
  button,input,optgroup,select,textarea {{font-family:inherit;font-size:100%;font-weight:inherit;line-height:inherit;letter-spacing:inherit;color:inherit;margin:0;padding:0;}}
  button,select {{text-transform:none;}}
  button,input:where([type=button]),input[type=reset],input[type=submit] {{-webkit-appearance:button;background-color:transparent;background-image:none;}}
  ::-webkit-inner-spin-button,::-webkit-outer-spin-button {{height:auto;}}
  ::-webkit-file-upload-button {{-webkit-appearance:button;font:inherit;}}
  img,svg,video,canvas,audio,iframe,embed,object {{display:block;vertical-align:middle;}}
  img,video {{max-width:100%;height:auto;}}
  input::placeholder,textarea::placeholder {{opacity:1;color:#9ca3af;}}
  button,[role=button] {{cursor:pointer;}}
  :disabled {{cursor:default;}}
  textarea {{resize:vertical;}}
  progress {{vertical-align:baseline;}}
  [hidden] {{display:none;}}

  /* ===== 以下为原有样式，未做任何改动 ===== */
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
  .overlay svg {{
    position:absolute!important;
    left:8px!important; top:8px!important;
    width:min(56px,40%)!important;
    height:min(56px,40%)!important;
    color:#fff!important;
    fill:#fff!important;
    opacity:1!important;
    z-index:20!important;
    pointer-events:none;
    filter:drop-shadow(0 2px 6px rgba(0,0,0,.75));
  }}

  .video-wrapper,.audio-wrapper {{
    position:relative;width:100%;background:#000;border-radius:8px;overflow:hidden;
    cursor:pointer;aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;
  }}
  .video-wrapper video {{width:100%;height:100%;object-fit:cover;transition:object-fit .3s ease, background .3s ease;}}
  .playing video {{ object-fit:contain; }}
  :fullscreen video {{
    width:100%;
    height:100%;
    object-fit:contain;
    background:black;
    display:block;
    margin:0 auto;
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
  .custom-controls input[type="range"] {{flex:1;height:6px;background:#444;border-radius:3px;}}
  .custom-controls input[type="range"]::-webkit-slider-thumb,
  .custom-controls input[type="range"]::-moz-range-thumb {{
    width:18px;height:18px;background:var(--accent);border-radius:50%;
    box-shadow:0 0 12px rgba(255,255,255,0.5);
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

  body::before {{ content:"TPL-V4-OK"; position:fixed; top:0; left:50%; transform:translateX(-50%);
    background:#e11d48; color:#fff; padding:4px 12px; z-index:999999; font-size:14px; }}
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
    <img id="modal-img" src="" alt="">
  </div>
</div>

<script>
  let allGroups = {{}};

  let currentImages = [],
      currentIndex = -1,
      currentBatch = 0;

  let scale = 1,
      translateX = 0,
      translateY = 0,
      isDragging = false,
      startX, startY;

  const modalImg = document.getElementById("modal-img");

  function $(id){{ return document.getElementById(id); }}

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

  function detectRoot(entries) {{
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
    return "";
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
      if (rootPrefix) {{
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
      li.dataset.path = node.relPath || "";

      const hasKids = node.children.size > 0;
      const key = node.relPath || "";
      if (hasKids && expandedSet.has(key)) li.classList.add("open");

      const title = document.createElement("div");
      title.className = "group-title";

      if (hasKids) {{
        const arrow = document.createElement("span");
        arrow.className = "tree-arrow";
        arrow.innerHTML = '<svg viewBox="0 0 10 10"><path d="M2 1 L8 5 L2 9 Z"/></svg>';
        title.appendChild(arrow);
        arrow.addEventListener("click", (e) => {{
          e.stopPropagation();
          if (expandedSet.has(key)) expandedSet.delete(key);
          else expandedSet.add(key);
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
          const willOpen = !expandedSet.has(key);
          if (willOpen) expandedSet.add(key);
          else expandedSet.delete(key);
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

    const selfHit = (node, seg) => {{
      const name = (node.displayName || seg || "").toLowerCase();
      const path = (node.relPath || "").toLowerCase();
      return normalizedQuery && (name.includes(normalizedQuery) || path.includes(normalizedQuery));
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
          if (normalizedQuery && child.relPath) expandedSet.add(child.relPath);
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

    const showRootFiles = rootFiles && (!normalizedQuery ||
      "根目录".includes(normalizedQuery) || rootFiles.fullPath.toLowerCase().includes(normalizedQuery));

    if (showRootFiles) {{
      const rootLi = document.createElement("li");
      rootLi.className = "node";
      const rootTitle = document.createElement("div");
      rootTitle.className = "group-title";
      const rootSpan = document.createElement("span");
      rootSpan.className = "group-name";
      rootSpan.textContent = `根目录（${{rootFiles.count}} 项）`;
      rootSpan.style.marginLeft = "0";
      if (normalizedQuery) {{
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

  const BATCH_SIZE = 30;

  let isLoading = false;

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

  function stripExtension(name, ext) {{
      const regex = new RegExp("\\." + ext + "$", "i");
      return name.replace(regex, "");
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
      background:url("${{bgUrl}}") center/cover no-repeat;
      border-radius:8px;
      filter:blur(2px) brightness(0.78);
      transition:filter .4s;
    `;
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
      background:url("${{bgUrl}}") center/cover no-repeat;
      border-radius:8px;
      filter:blur(2px) brightness(0.78);
      transition:filter .4s;
    `;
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
      background:url("${{bgUrl}}") center/cover no-repeat;
      border-radius:8px;
      filter:blur(2px) brightness(0.78);
      transition:filter .4s;
    `;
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
    const displayName = stripExtension(stripExtension(rawName, "txt"), "log");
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
      background:url("${{bgUrl}}") center/cover no-repeat;
      border-radius:8px;
      filter:blur(2px) brightness(0.78);
      transition:filter .4s;
    `;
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

  function deleteTile(tile) {{
    const filename = tile.querySelector(".filename");
    if (filename) removeFilenameEffect(filename);
    tile.remove();
  }}

  function clearGrid() {{
    const grid = document.getElementById("grid");
    const tiles = grid.querySelectorAll(".tile");

    tiles.forEach(tile => {{
      const filename = tile.querySelector(".filename");
      if (filename) removeFilenameEffect(filename);
      tile.remove();
    }});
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

    const getDisplayName = (item) => item.name || item.file.split("/").pop();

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
      // ✅ 修复：图片也用 1:1 的 wrapper，保证与视频/PDF/HTML 等 tile 高度一致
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

      // ✅ 图片文件名也叠加在预览区底部，风格与其它文件一致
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
        thumb.style.cssText = `position:absolute;inset:0;background:url("${{item.poster || "./icons/audio_demo.png"}}") center/cover no-repeat;border-radius:8px;`;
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

      const media = document.createElement(item.type);
      media.src = item.file;
      media.preload = item.type === "video" ? "metadata" : "none";
      if (item.type === "video") {{
        media.poster = item.poster || "./icons/video_demo.png";
        media.controls = false;
      }}

      const player = createPlayer(item.type, media, wrapper);
      wrapper.appendChild(media);
      wrapper.appendChild(player);
      wrapper.appendChild(createFilename(getDisplayName(item)));

      const overlayEl = wrapper.querySelector(".overlay");
      if (overlayEl) {{
        const toggleOverlay = () => {{
          overlayEl.style.opacity = wrapper.classList.contains("playing") ? "0" : "";
        }};
        const observer = new MutationObserver(toggleOverlay);
        observer.observe(wrapper, {{ attributes: true, attributeFilter: ["class"] }});
        toggleOverlay();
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
        otherBtn.querySelector(".play-icon").style.display = "block";
        otherBtn.querySelector(".pause-icon").style.display = "none";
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
    const playIcon  = player.querySelector(".play-icon");
    const pauseIcon = player.querySelector(".pause-icon");
    const progress  = player.querySelector(".progress");
    const timeLabel = player.querySelector(".time");
    const loopBtn   = player.querySelector(".loop");

    const togglePlay = () => {{
      stopOtherPlayers(wrapper);

      if (media.paused) {{
        media.play().catch(err => {{
          console.error("⚠ 播放失败：", err, media.src);

          if (currentPlaying === wrapper) {{
            wrapper.classList.remove("playing");
            playIcon.style.display = "block";
            pauseIcon.style.display = "none";
            currentPlaying = null;

            if (media.tagName === "VIDEO") resetCover(media);
          }}
        }});

        wrapper.classList.add("playing");
        playIcon.style.display  = "none";
        pauseIcon.style.display = "block";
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

    media.addEventListener("timeupdate", () => {{
      const p = media.duration ? (media.currentTime / media.duration) * 100 : 0;
      progress.value = p;
      timeLabel.textContent = formatTime(media.currentTime) + " / " + formatTime(media.duration);
    }});

    progress.addEventListener("input", () => {{
      const p = progress.value;
      if (!isNaN(media.duration) && media.duration > 0) {{
        media.currentTime = (p / 100) * media.duration;
      }}
    }});

    media.addEventListener("ended", () => {{
      wrapper.classList.remove("playing");
      playIcon.style.display  = "block";
      pauseIcon.style.display = "none";
      currentPlaying = null;
      if (media.tagName === "VIDEO") resetCover(media);
    }});

    if (type === "video") {{
      player.querySelector(".pip")?.addEventListener("click", () => {{
        if (document.pictureInPictureEnabled && media.requestPictureInPicture) {{
          media.requestPictureInPicture();
        }}
      }});
      player.querySelector(".fs")?.addEventListener("click", () => media.requestFullscreen());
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

  function updateTransform() {{
    modalImg.style.transform =
      `rotate(${{rotation}}deg) scale(${{scale}}) translate(${{translateX}}px, ${{translateY}}px)`;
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
    currentIndex = i;
    modalImg.src = currentImages[i].file;
    $("modal").classList.add("open");
    $("modal-counter").textContent = currentImages.length > 1 ? `${{i + 1}} / ${{currentImages.length}}` : "";
    rotation = 0;
    updateTransform();
  }}

  function resetTransform() {{
    scale = 1; translateX = 0; translateY = 0; rotation = 0;
    updateTransform();
  }}

  function closeModal(e) {{
    if (e) e.stopPropagation();
    if (!e || e.target.id === "modal" || e.target.classList.contains("modal-close")) {{
      $("modal").classList.remove("open");
      modalImg.src = "";
      resetTransform();
    }}
  }}

  function changeImage(e, step) {{
    e.stopPropagation();
    let i = currentIndex + step;
    if (i >= 0 && i < currentImages.length) {{
      currentIndex = i;
      openModal(i);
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
