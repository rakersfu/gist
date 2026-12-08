#!/tmp/venv/bin/python3
import yaml
from pathlib import Path
import os

# 正确读取容器环境变量
WORK_DIR = Path(os.environ.get("MEDIA_DIR", "/media"))
CONFIG_PATH = WORK_DIR / "conf.yml"

TEMPLATE_HEAD = """<!DOCTYPE html>
<html lang="zh">
<head>
  <meta charset="UTF-8">
  <title>{title}</title>
  <link rel="icon" type="image/x-icon" href="../icons/google.ico">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <style>
    :root {{
      --card-min-width: 180px;
      --card-padding: 0.6rem;
      --card-radius: 8px;
      --card-gap: 0.8rem;
      --card-title-size: 0.95rem;
      --card-desc-size: 0.82rem;
      --icon-size: 14px;
      --card-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }}
    body {{ font-family: sans-serif; margin: 0; background: #f4f6f9; color: #333; }}
    header {{ background: #2563eb; color: white; padding: 0.8rem 1.2rem; }}
    header h1 {{ margin: 0; font-size: 1.2rem; }}
    .container {{ max-width: 1100px; margin: auto; padding: 1.2rem; }}
    h2 {{ border-bottom: 2px solid #e5e7eb; padding-bottom: 0.4rem; margin-top: 1.4rem; font-size: 1.1rem; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(var(--card-min-width), 1fr)); gap: var(--card-gap); margin-top: 0.9rem; }}
    .card {{ background: white; border-radius: var(--card-radius); padding: var(--card-padding); box-shadow: var(--card-shadow); transition: transform 0.15s, box-shadow 0.15s; }}
    .card:hover {{ transform: translateY(-3px); box-shadow: 0 4px 10px rgba(0,0,0,0.08); }}
    .card a {{ text-decoration: none; color: inherit; display: block; }}
    .card-title {{ display: flex; align-items: center; font-weight: 600; margin-bottom: 0.4rem; font-size: var(--card-title-size); }}
    .card-title img {{ width: var(--icon-size); height: var(--icon-size); margin-right: 0.4rem; object-fit: contain; border-radius: 3px; }}
    .card-desc {{ font-size: var(--card-desc-size); color: #666; line-height: 1.2; max-height: 3.6em; overflow: hidden; text-overflow: ellipsis; }}
    @media (max-width: 480px) {{
      :root {{
        --card-min-width: 140px;
        --card-padding: 0.5rem;
        --icon-size: 12px;
        --card-title-size: 0.95rem;
        --card-desc-size: 0.78rem;
      }}
    }}
  </style>
</head>
<body>
<header><h1>{title}</h1></header>
<div class="container">
"""

TEMPLATE_FOOT = """
</div>
</body>
</html>
"""

def generate_html(config):
    parts = [TEMPLATE_HEAD.format(title=config.get("title", "导航页面"))]
    for group in config.get("groups", []):
        parts.append(f"<h2>{group['name']}</h2>")
        parts.append('<div class="grid">')
        for link in group.get("links", []):
            icon = link.get('icon', '')
            if icon:
                # 相对路径自动加 ../，保持 http/https/绝对路径/已带 ../ 不变
                if not icon.startswith(('http://', 'https://', '/', '../')):
                    icon = f"../{icon}"
                icon_html = f'<img src="{icon}" alt="icon">'
            else:
                icon_html = '<span style="display:inline-block;width:var(--icon-size);height:var(--icon-size);margin-right:0.4rem;"></span>'
            parts.append(f"""
            <div class="card">
              <a href="{link['url']}" target="_blank" rel="noopener noreferrer">
                <div class="card-title">
                  {icon_html}{link['name']}
                </div>
                <div class="card-desc">{link.get('desc', '')}</div>
              </a>
            </div>
            """)
        parts.append('</div>')
    parts.append(TEMPLATE_FOOT)
    return "\n".join(parts)

if __name__ == "__main__":
    print("🔧 正在生成导航页面...")

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"未找到配置文件: {CONFIG_PATH}")

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    html = generate_html(config)

    # /media/data 中直接生成真实文件，不再通过软链接指向 /media/nav.html
    data_dir = WORK_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    output_file = data_dir / "nav.html"

    # 迁移时删除旧的 nav.html 软链接；普通文件不删除
    if output_file.is_symlink():
        output_file.unlink()

    output_file.write_text(html, encoding="utf-8")

    # 创建 entrypoint.log 软链接到 data 目录
    log_link_file = data_dir / "entrypoint.log"
    log_target_file = Path("/app/logs/entrypoint.log")

    if log_link_file.exists() or log_link_file.is_symlink():
        log_link_file.unlink()

    log_link_file.symlink_to(log_target_file)
    print(f"🔗 已创建软链接: {log_link_file} -> {log_target_file}")

    try:
        uid = os.getpwnam("appuser").pw_uid
        gid = os.getpwnam("appuser").pw_gid
        os.chown(output_file, uid, gid)
        os.chmod(output_file, 0o644)
    except Exception:
        pass

    print(f"✅ 已生成 {output_file}")
