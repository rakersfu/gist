#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_mvp_md_v10.py（修订版）

────────────────────────────────────────────────────────────
本次修订内容
────────────────────────────────────────────────────────────
1. [BUGFIX · 核心] 消除 .webp 派生文件对 processed 的抢占
   - 预先计算本目录中"存在位图源文件"的 stem 集合 src_stems
   - 若 xxx.webp 命中 src_stems，则直接跳过，交由源图分支统一负责
     mtime 校验 / 重新转码 / 缩略图登记
   修复现象：Path.iterdir() 的枚举顺序由文件系统决定（ext4 为 hash 序）。
   当 a.webp 先于 a.jpg 被枚举时，.webp 分支会抢先 processed.add("a")，
   随后 a.jpg 命中通用 `if name.lower() in processed: continue` 被整体丢弃
   ——既不登记 webp 转码任务，也不刷新 mtime。结果是源图后续修改
   永远不会反映到 a.webp，且全程无任何日志，属静默失效。

2. [可诊断性] ensure_*_task 返回 (path, status)，status ∈ {created, skipped, failed}
   任务结束后汇总打印"新生成 / 已是最新跳过 / 失败"三项计数，
   便于从 INFO 日志直接判断增量逻辑是否按预期工作。

3. [加固] Markdown 封面查找：
   - 复用目录列举结果，零额外 stat
   - 大小写不敏感（Linux 下原先找不到 .JPG）
   - 按扩展名优先级选取，不再受 set 遍历顺序影响

4. [加固] is_excluded_path 改为基于 root 的相对路径判断，
   避免扫描根位于名为 assets / icons 等父目录下时整树被误排除。

5. [加固] 原子写前确保父目录存在；HTML 压缩率计算增加除零保护。

6. [清理] 移除未使用的 save_kwargs 死代码；标注 --batch 为兼容保留参数。

────────────────────────────────────────────────────────────
未改变的行为（有意保留）
────────────────────────────────────────────────────────────
- 扫描根目录自身（entry == "."）仍被跳过，根下第一层文件不入相册
- 同名不同扩展（如 a.jpg 与 a.mp3）仍只保留先扫到的一个
- ENABLE_MINIFY 仍默认开启，--minify 为幂等追加开关
- 退出码语义：1 根目录缺失 / 2 groups.json 写失败 / 3 模板不可用 / 4 HTML 写失败
"""
from __future__ import annotations

import argparse
import json
import logging
import mimetypes
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import htmlmin
from PIL import Image, ImageOps

# 兼容：如果 html_template_mvp 在别的位置需要调整导入
try:
    # from html_template_mvp import generate_html
    from html_template import generate_html
except Exception:
    generate_html = None  # type: ignore

# 默认配置
DEFAULT_BATCH_SIZE = 30
EXCLUDE_DIRS = {
    "__pycache__", ".git", ".vscode", "icons", ".idea",
    "node_modules", "assets", ".venv", "thumbnails",
}
ENABLE_MINIFY = True  # 默认开启；--minify 为幂等追加开关
IMAGE_EXTS_SRC = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".jfif"}
IMAGE_EXTS_ANY = IMAGE_EXTS_SRC | {".webp", ".gif"}
AUDIO_EXTS = {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac"}
VIDEO_EXTS = {".mp4", ".webm", ".mov", ".avi", ".mkv"}
TEXT_EXTS = {".txt", ".log"}
PDF_EXT = ".pdf"
HTML_EXTS = {".html", ".htm"}

# Markdown 封面选取优先级（同 stem 多张图时取第一个命中的）
POSTER_EXT_PRIORITY = [".webp", ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".jfif"]

THUMB_SIZE = (320, 320)

# logging
logger = logging.getLogger("generate_mvp")
handler = logging.StreamHandler()
formatter = logging.Formatter("%(levelname)s: %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="终极无重复多媒体墙生成器（优化版·修订）")
    parser.add_argument("--dir", default=".", help="扫描根目录（默认当前目录）")
    parser.add_argument("--output", default="index.html",
                        help="输出 HTML 文件（相对于脚本目录或绝对路径）")
    parser.add_argument("--batch", type=int, default=DEFAULT_BATCH_SIZE,
                        help="懒加载批次（兼容保留，当前未使用）")
    parser.add_argument("--minify", action="store_true", help="压缩 HTML 源代码（幂等）")
    parser.add_argument("--workers", type=int, default=4, help="并发 worker 数（用于图片转码/缩略图）")
    parser.add_argument("--force", action="store_true", help="强制重新生成 webp/缩略图（忽略时间戳）")
    parser.add_argument("--dry-run", action="store_true",
                        help="只扫描并生成 groups.json，不实际转码/写入 HTML（仍会写 groups.json）")
    parser.add_argument("--skip-webp", action="store_true",
                        help="跳过 webp 转码（只记录原始图片路径，不生成 webp）")
    parser.add_argument("--skip-thumb", action="store_true", help="跳过缩略图生成（节省时间）")
    parser.add_argument("--quiet", action="store_true", help="安静模式（最小日志输出）")
    return parser.parse_args()


def is_excluded_path(path: Path, root: Optional[Path] = None) -> bool:
    """
    按路径段判断是否应该排除（避免部分匹配误判）。

    当提供 root 时，只检查 root 之下的相对路径段：
    - 扫描根自身永远不被排除（即使它名为 assets）
    - 避免 /home/user/assets/photos 这类路径导致整棵树被误杀
    """
    if root is not None:
        try:
            parts = path.relative_to(root).parts
        except ValueError:
            parts = path.parts
    else:
        parts = path.parts
    return any(part in EXCLUDE_DIRS for part in parts)


def _atomic_write_text(path: Path, text: str, encoding: str = "utf-8") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding=encoding)
    tmp.replace(path)


def _can_open_image(src_path: Path) -> bool:
    """
    快速校验一个图片文件是否可被 Pillow 正常打开/解码。
    用于在提交缩略图任务前过滤掉损坏或不可读的文件。
    """
    try:
        if not src_path.exists():
            return False
        with Image.open(src_path) as img:
            img.verify()
        return True
    except Exception:
        return False


def ensure_webp_task(
    src_path: Path, webp_path: Path, force: bool
) -> Tuple[Optional[Path], str]:
    """
    将 src_path 转为 webp 保存到 webp_path。

    返回 (path, status)：
      - (webp_path, "skipped") 目标已存在且不旧于源文件
      - (webp_path, "created") 本次实际完成转码
      - (None,      "failed")  转码失败
    """
    try:
        if webp_path.exists():
            if not force and webp_path.stat().st_mtime >= src_path.stat().st_mtime:
                logger.debug("跳过已存在的 webp（未过期）: %s", webp_path)
                return webp_path, "skipped"

        with Image.open(src_path) as img:
            img = ImageOps.exif_transpose(img)
            # WebP 原生支持 alpha：有 alpha 就原样存，否则转 RGB
            if img.mode in ("RGBA", "LA") or ("transparency" in img.info):
                img.save(webp_path, "WEBP", quality=85, method=6)
            else:
                img.convert("RGB").save(webp_path, "WEBP", quality=85, method=6)

        logger.info("生成 webp: %s", webp_path)
        return webp_path, "created"
    except Exception as e:
        logger.warning("生成 webp 失败：%s -> %s (%s)", src_path, webp_path, e)
        return None, "failed"


def ensure_thumb_task(
    src_path: Path, thumb_path: Path, size=THUMB_SIZE, force: bool = False
) -> Tuple[Optional[Path], str]:
    """
    为 src_path 生成缩略图到 thumb_path。

    返回 (path, status)：语义同 ensure_webp_task。
    """
    try:
        if not src_path.exists():
            logger.warning("缩略图源文件不存在，跳过: %s", src_path)
            return None, "failed"

        thumb_path.parent.mkdir(parents=True, exist_ok=True)
        if thumb_path.exists():
            if not force and thumb_path.stat().st_mtime >= src_path.stat().st_mtime:
                logger.debug("跳过已存在的 thumb（未过期）: %s", thumb_path)
                return thumb_path, "skipped"

        # 先校验可打开，避免损坏文件导致后续异常
        with Image.open(src_path) as probe:
            probe.verify()

        with Image.open(src_path) as img:
            img = ImageOps.exif_transpose(img)
            thumb = img.copy()
            thumb.thumbnail(size, Image.LANCZOS)
            if thumb.mode in ("RGBA", "LA"):
                thumb.save(thumb_path, "WEBP", quality=70, method=6)
            else:
                thumb.convert("RGB").save(thumb_path, "WEBP", quality=70, method=6)

        logger.info("生成缩略图: %s", thumb_path)
        return thumb_path, "created"
    except Exception as e:
        logger.warning("生成缩略图失败：%s -> %s (%s)", src_path, thumb_path, e)
        return None, "failed"


def guess_mime(path: Path) -> Optional[str]:
    mime, _ = mimetypes.guess_type(str(path))
    return mime


def build_groups(
    root: Path,
    workers: int = 4,
    force: bool = False,
    dry_run: bool = False,
    skip_webp: bool = False,
    skip_thumb: bool = False,
) -> Dict[str, List[Dict]]:
    """
    扫描 root，构建 groups 字典。并行执行需要的转码任务（除 dry_run）。
    返回结构与原脚本兼容（键为相对路径字符串）。
    """
    groups: Dict[str, List[Dict]] = {}
    tasks: List[Dict] = []

    for dirpath, dirnames, _ in os.walk(root):
        # 剪枝子目录（按目录名，避免进入排除目录）
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        dirp = Path(dirpath)

        if is_excluded_path(dirp, root):
            logger.debug("跳过目录（在排除列表中）: %s", dirp)
            continue

        entry = dirp.relative_to(root).as_posix()
        if entry == ".":
            # 有意保留原行为：扫描根自身的文件不入相册
            continue

        try:
            listing = list(dirp.iterdir())
        except Exception as e:
            logger.warning("无法列出目录 %s: %s", dirp, e)
            continue

        # ── BUGFIX 关键一：预计算"本目录存在位图源文件"的 stem 集合 ──
        # 命中该集合的 xxx.webp 属于脚本自动生成的派生文件，
        # 必须由源图分支负责 mtime 校验与重新转码，
        # 绝不能在 .webp 分支里抢占 processed（否则依赖 iterdir 顺序）。
        src_stems = {
            q.stem.lower()
            for q in listing
            if q.is_file() and q.suffix.lower() in IMAGE_EXTS_SRC
        }

        # 复用 listing 构建 stem -> {ext: 文件名} 索引，用于 Markdown 封面查找
        ext_index: Dict[str, Dict[str, str]] = {}
        for q in listing:
            if not q.is_file():
                continue
            qext = q.suffix.lower()
            if qext in IMAGE_EXTS_ANY:
                ext_index.setdefault(q.stem.lower(), {})[qext] = q.name

        items: List[Dict] = []
        processed = set()

        for p in listing:
            if not p.is_file():
                continue

            name = p.stem
            ext = p.suffix.lower()

            if name.lower().endswith("_thumb"):
                # 跳过显式的缩略图文件
                continue

            rel_file = Path(entry) / p.name
            rel_file_posix = rel_file.as_posix()

            # Markdown 文件优先查找同名图片作为 poster（保留原行为，修正查找方式）
            if ext in (".md", ".markdown"):
                poster = None
                imgs = ext_index.get(name.lower(), {})
                for img_ext in POSTER_EXT_PRIORITY:
                    if img_ext in imgs:
                        poster = (Path(entry) / imgs[img_ext]).as_posix()
                        break
                items.append({
                    "name": p.name,
                    "file": rel_file_posix,
                    "type": "markdown",
                    "thumb": poster,
                })
                continue

            if name.lower() in processed:
                continue

            # 图片源文件：需要生成 webp 和缩略图（可分别跳过）
            if ext in IMAGE_EXTS_SRC:
                webp_name = name + ".webp"
                webp_rel = (Path(entry) / webp_name).as_posix()
                webp_path = dirp / webp_name
                src_path = p

                thumb_rel = None
                thumb_path = dirp / "thumbnails" / (name + "_thumb.webp")

                if not skip_webp:
                    tasks.append({
                        "type": "webp", "src": src_path, "dst": webp_path, "force": force,
                    })
                    # 缩略图始终基于原图 src_path 生成，不依赖 webp 是否成功
                    if not skip_thumb:
                        tasks.append({
                            "type": "thumb", "src": src_path, "dst": thumb_path, "force": force,
                        })
                        thumb_rel = (Path(entry) / "thumbnails" / (name + "_thumb.webp")).as_posix()
                else:
                    # 不生成 webp：直接使用原图作为 file；thumb 仍可基于原图生成
                    if not skip_thumb:
                        tasks.append({
                            "type": "thumb", "src": src_path, "dst": thumb_path, "force": force,
                        })
                        thumb_rel = (Path(entry) / "thumbnails" / (name + "_thumb.webp")).as_posix()
                    webp_rel = rel_file_posix

                items.append({
                    "name": webp_name if not skip_webp else p.name,
                    "file": webp_rel,
                    "thumb": thumb_rel,
                    "type": "image",
                })
                processed.add(name.lower())

            elif ext == ".webp":
                # ── BUGFIX 关键二：派生 webp 让位于同名源图 ──
                # 放在 _can_open_image() 之前，避免为将被丢弃的文件白读一次磁盘。
                if name.lower() in src_stems:
                    logger.debug("跳过自动生成的 webp（由同名源图负责刷新）: %s", p)
                    continue

                thumb_rel = None
                if not skip_thumb:
                    thumb_path = dirp / "thumbnails" / (name + "_thumb.webp")
                    if _can_open_image(p):
                        tasks.append({
                            "type": "thumb", "src": p, "dst": thumb_path, "force": force,
                        })
                        thumb_rel = (Path(entry) / "thumbnails" / (name + "_thumb.webp")).as_posix()
                    else:
                        logger.warning("webp 源文件不可用（不存在或无法识别），跳过缩略图: %s", p)

                items.append({
                    "name": p.name,
                    "file": rel_file_posix,
                    "thumb": thumb_rel,
                    "type": "image",
                })
                processed.add(name.lower())

            elif ext == ".gif":
                items.append({
                    "name": p.name, "file": rel_file_posix, "type": "image",
                })
                processed.add(name.lower())

            elif ext in AUDIO_EXTS:
                mime = guess_mime(p) or ("audio/mpeg" if ext == ".mp3" else f"audio/{ext[1:]}")
                items.append({
                    "name": p.name, "file": rel_file_posix, "type": "audio", "mime": mime,
                })
                processed.add(name.lower())

            elif ext in VIDEO_EXTS:
                items.append({
                    "name": p.name, "file": rel_file_posix, "type": "video",
                })
                processed.add(name.lower())

            elif ext in TEXT_EXTS:
                items.append({
                    "name": p.name, "file": rel_file_posix, "type": "text",
                })
                processed.add(name.lower())

            elif ext == PDF_EXT:
                items.append({
                    "name": p.name, "file": rel_file_posix, "type": "pdf",
                })
                processed.add(name.lower())

            elif ext in HTML_EXTS:
                items.append({
                    "name": p.name, "file": rel_file_posix, "type": "html",
                })
                processed.add(name.lower())

        if items:
            items.sort(key=lambda x: x["name"].lower())
            groups[entry] = items

    # dry-run：只列出任务但不执行（仍返回 groups）
    if dry_run:
        logger.info("dry-run: 跳过转码任务执行（共 %d 个任务）", len(tasks))
        return groups

    # 并行执行任务
    if tasks:
        logger.info("执行 %d 个转码/缩略图任务，workers=%d", len(tasks), workers)
        stats = {"created": 0, "skipped": 0, "failed": 0}

        with ThreadPoolExecutor(max_workers=workers) as ex:
            future_to_task: Dict = {}
            for t in tasks:
                if t["type"] == "webp":
                    future = ex.submit(ensure_webp_task, t["src"], t["dst"], t["force"])
                elif t["type"] == "thumb":
                    future = ex.submit(ensure_thumb_task, t["src"], t["dst"], THUMB_SIZE, t["force"])
                else:
                    continue
                future_to_task[future] = t

            for fut in as_completed(future_to_task):
                targs = future_to_task[fut]
                try:
                    _res, status = fut.result()
                    stats[status] = stats.get(status, 0) + 1
                    logger.debug("任务完成: %s -> %s (结果: %s)",
                                 targs.get("src"), targs.get("dst"), status)
                except Exception as exc:
                    stats["failed"] += 1
                    logger.warning("任务执行异常: %s -> %s (%s)",
                                   targs.get("src"), targs.get("dst"), exc)

        logger.info("转码任务结果：新生成 %d，已是最新跳过 %d，失败 %d",
                    stats["created"], stats["skipped"], stats["failed"])

    return groups


def main() -> None:
    args = parse_args()
    if args.quiet:
        logger.setLevel(logging.WARNING)
    logger.debug("args: %s", args)

    script_dir = Path(__file__).resolve().parent
    root = Path(args.dir).resolve()

    # 输出 HTML 路径：相对路径基于脚本目录，绝对路径按原值
    output_path = Path(args.output)
    if not output_path.is_absolute():
        output_path = (script_dir / output_path).resolve()

    if not root.exists():
        logger.error("扫描根目录不存在：%s", root)
        sys.exit(1)

    logger.info("正在扫描 → %s", root)
    groups = build_groups(
        root,
        workers=args.workers,
        force=args.force,
        dry_run=args.dry_run,
        skip_webp=args.skip_webp,
        skip_thumb=args.skip_thumb,
    )

    total_items = sum(len(v) for v in groups.values())
    logger.info("完成扫描：%d 个相册，%d 个文件", len(groups), total_items)
    for k, v in groups.items():
        logger.info("   %s (%d 项)", k, len(v))

    # groups.json 写到 output 文件同目录
    groups_path = output_path.parent / "groups.json"
    try:
        groups_json_text = json.dumps(groups, ensure_ascii=False, indent=2)
        _atomic_write_text(groups_path, groups_json_text, encoding="utf-8")
        logger.info("已生成 groups.json → %s", groups_path)
    except Exception as e:
        logger.error("写 groups.json 失败：%s", e)
        sys.exit(2)

    # 生成 HTML（依赖外部的 generate_html()）
    if generate_html is None:
        logger.error("无法导入 generate_html()：请确保 html_template.py 可用并在路径中")
        sys.exit(3)

    html = generate_html()
    if not isinstance(html, str):
        logger.error("generate_html() 返回值类型异常：%s", type(html))
        sys.exit(3)

    original_size = len(html.encode("utf-8"))
    if ENABLE_MINIFY or args.minify:
        try:
            html_min = htmlmin.minify(html, remove_empty_space=True)
            minified_size = len(html_min.encode("utf-8"))
            ratio = (1 - minified_size / original_size) * 100.0 if original_size else 0.0
            logger.info("已启用 HTML 压缩 → 原始 %.2f KB → 压缩后 %.2f KB，压缩率 %.2f%%",
                        original_size / 1024.0, minified_size / 1024.0, ratio)
            html = html_min
        except Exception as e:
            logger.warning("HTML 压缩失败，使用原始 HTML：%s", e)
    else:
        logger.info("未启用 HTML 压缩 → 文件大小 %.2f KB", original_size / 1024.0)

    if args.dry_run:
        logger.info("dry-run: 跳过写入 HTML（已生成 groups.json）")
        return

    try:
        _atomic_write_text(output_path, html, encoding="utf-8")
        logger.info("生成完成 → %s", output_path)
    except Exception as e:
        logger.error("写入 HTML 失败：%s", e)
        sys.exit(4)


if __name__ == "__main__":
    main()
