import html
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from flask import current_app, Flask, Response, url_for

from .icons import icon_svg
import markdown
from werkzeug.utils import secure_filename

ALLOW_ROBOTS = True

# Assets only the local admin interface uses. They ship with the static export because the
# admin templates are rendered by the same machinery, but they do not belong in the sitemap.
SITEMAP_EXCLUDED_FILES = frozenset({"css/admin.css"})
SITEMAP_EXCLUDED_PREFIXES = ("js/admin/",)


def _site_content_path(app: Flask) -> Path:
    return Path(app.root_path) / "content" / "siteContent.json"


def _site_meta_path(app: Flask) -> Path:
    return Path(app.root_path) / "content" / "siteMeta.json"


def _gallery_data_path(app: Flask) -> Path:
    return Path(app.root_path) / "content" / "gallery.json"


def _videos_path(app: Flask) -> Path:
    return Path(app.root_path) / "content" / "videos.json"


def _gallery_images_path(app: Flask) -> Path:
    return Path(app.root_path) / "static" / "images"


def _create_robots_txt() -> str:
    if ALLOW_ROBOTS:
        return "User-agent: *\nAllow: /\n"
    else:
        return "User-agent: *\nDisallow: /\n"


def _load_site_content_payload(app: Flask) -> dict[str, object]:
    content_path = _site_content_path(app)
    raw_content = content_path.read_text(encoding="utf-8")

    data = json.loads(raw_content)
    return data


def _prepare_site_content(content: dict[str, object]) -> dict[str, object]:
    hero_defaults = {
        "eyebrow": "Story, work, and ways to connect",
        "title": "Bobby Ludlam",
        "intro": (
            "Austin comedian, writer, artist, and creator working across "
            "stand-up, film, and unusually sincere big ideas."
        ),
    }
    raw_hero = content.get("hero", {})
    hero = hero_defaults | raw_hero if isinstance(
        raw_hero, dict) else hero_defaults
    pages = {key: value for key, value in content.items() if key != "hero"}
    return {"hero": hero, "pages": pages}


def _load_site_content(app: Flask) -> dict[str, object]:
    return _prepare_site_content(_load_site_content_payload(app))


def _render_content_markdown(content: dict[str, object]) -> dict[str, object]:
    pages = content.get("pages", {})
    if not isinstance(pages, dict):
        return content

    rendered_pages = {}
    for page_key, page in pages.items():
        if not isinstance(page, dict):
            rendered_pages[page_key] = page
            continue

        rendered_page = dict(page)
        sections = page.get("sections", [])
        if isinstance(sections, list):
            rendered_sections = []
            for section in sections:
                if not isinstance(section, dict):
                    rendered_sections.append(section)
                    continue
                rendered_section = dict(section)
                blocks = section.get("blocks", [])
                if isinstance(blocks, list):
                    source = "\n\n".join(
                        _content_block_markdown(block)
                        for block in blocks
                        if isinstance(block, dict)
                    )
                    rendered_section["markdown_html"] = markdown.markdown(
                        source)
                rendered_sections.append(rendered_section)
            rendered_page["sections"] = rendered_sections
        rendered_pages[page_key] = rendered_page

    return {**content, "pages": rendered_pages}


def _content_block_markdown(block: dict[str, object]) -> str:
    block_type = block.get("type")
    if block_type == "paragraph":
        segments = block.get("segments", [])
        if not isinstance(segments, list):
            return ""
        return "".join(
            _content_segment_markdown(segment)
            for segment in segments
            if isinstance(segment, dict)
        )
    if block_type == "list":
        items = block.get("items", [])
        if not isinstance(items, list):
            return ""
        list_items = []
        for item in items:
            if isinstance(item, list):
                item_content = "".join(
                    _content_segment_markdown(segment)
                    for segment in item
                    if isinstance(segment, dict)
                )
                list_items.append(f"<li>{item_content}</li>")
        return f'<ul class="content-list">{"".join(list_items)}</ul>'
    if block_type == "image":
        src = html.escape(str(block.get("src", "")), quote=True)
        alt = html.escape(str(block.get("alt", "")), quote=True)
        return (
            '<figure class="content-figure">'
            f'<img class="content-image" src="{src}" alt="{alt}" loading="lazy" />'
            f"<figcaption>{alt}</figcaption></figure>"
        )
    if block_type == "raw_html":
        return str(block.get("html", ""))
    return ""


def _content_segment_markdown(segment: dict[str, object]) -> str:
    text = html.escape(str(segment.get("text", "")))
    if segment.get("type") != "link":
        return text

    url = html.escape(str(segment.get("url", "")), quote=True)
    external_attributes = (
        ' target="_blank" rel="noopener noreferrer"' if "http" in url else ""
    )
    return f'<a href="{url}"{external_attributes}>{icon_svg(url)}{text}</a>'


def _default_site_meta() -> dict[str, object]:
    return {
        "common": {
            "title": "Bobby Ludlam | Austin Comedian, Writer & Artist",
            "description": (
                "Bobby Ludlam is an Austin comedian, writer, artist, and creator "
                "working across stand-up, film, and creative projects."
            ),
            "image": "images/bobby-ludlam-austin-1.jpg",
            "social_links": [
                {
                    "label": "Instagram",
                    "url": "https://www.instagram.com/thebobbyludlam/",
                },
            ],
        },
        "keywords": [
            "Bobby Ludlam",
            "Bobby Something",
            "Mohawk comedian",
            "Irish accent mohawk comedian",
            "comedy",
            "stand-up",
            "Austin comedian",
            "open mic comedy",
            "comedy documentary",
        ],
        "pages": {},
        "open_graph": {
            "type": "website",
            "site_name": "Bobby Ludlam",
        },
        "twitter": {
            "card": "summary_large_image",
        },
        "jsonld": {
            "@context": "https://schema.org",
            "@type": "Person",
        },
        "footer": {
            "summary": "Bobby Ludlam - Austin comedian, writer, artist, and creator.",
            "links": [
                {
                    "label": "Instagram",
                    "url": "https://www.instagram.com/thebobbyludlam/",
                },
                {
                    "label": "bobbyludlam.com",
                    "url": "https://bobbyludlam.com/",
                },
            ],
            "copyright_year": 2026,
            "credit": {
                "label": "All You Can GET",
                "url": "https://allucanget.biz",
                "text": "for Bobby Ludlam. All rights reserved.",
            },
        },
    }


def _merge_nested_dict(defaults: dict[str, object], values: dict[str, object]) -> dict[str, object]:
    merged = defaults.copy()
    for key, default_value in defaults.items():
        value = values.get(key)
        if isinstance(default_value, dict):
            merged[key] = _merge_nested_dict(
                default_value,
                value if isinstance(value, dict) else {},
            )
        elif isinstance(default_value, list):
            merged[key] = value if isinstance(value, list) else default_value
        else:
            merged[key] = value if value is not None else default_value

    for key, value in values.items():
        if key not in merged:
            merged[key] = value

    return merged


def _prepare_site_meta(meta: dict[str, object]) -> dict[str, object]:
    prepared = _merge_nested_dict(_default_site_meta(), meta)
    for field in ("title", "description", "image"):
        prepared.pop(field, None)

    legacy_fields = {
        "open_graph": ("title", "description", "image"),
        "twitter": ("title", "description", "image"),
        "jsonld": ("name", "description", "image", "sameAs"),
    }
    for section, fields in legacy_fields.items():
        values = prepared.get(section)
        if isinstance(values, dict):
            for field in fields:
                values.pop(field, None)

    return prepared


def _load_site_meta(app: Flask) -> dict[str, object]:
    meta_path = _site_meta_path(app)
    raw_meta = meta_path.read_text(encoding="utf-8")

    data = json.loads(raw_meta)
    return _prepare_site_meta(data)


def _page_meta(meta: dict[str, object], slug: str, canonical: str) -> dict[str, str]:
    """Resolve the title, description, image, and URL for one page.

    `siteMeta.json` keeps the sitewide values under `common` and per-page overrides under
    `pages.<slug>`; a page without an entry inherits the common values.
    """
    common = meta.get("common")
    common = common if isinstance(common, dict) else {}
    pages = meta.get("pages")
    pages = pages if isinstance(pages, dict) else {}
    override = pages.get(slug) if slug else pages.get("home")
    override = override if isinstance(override, dict) else {}

    def pick(field: str) -> str:
        value = override.get(field)
        if isinstance(value, str) and value.strip():
            return value
        fallback = common.get(field)
        return fallback if isinstance(fallback, str) else ""

    def pick_int(field: str, default: int) -> int:
        value = override.get(field)
        if isinstance(value, int) and value > 0:
            return value
        fallback = common.get(field)
        if isinstance(fallback, int) and fallback > 0:
            return fallback
        return default

    title = pick("title")
    return {
        "title": title,
        "description": pick("description"),
        "image": pick("image"),
        "image_width": pick_int("image_width", 1200),
        "image_height": pick_int("image_height", 630),
        "image_alt": pick("image_alt") or title,
        "canonical": canonical,
    }


def _save_site_content(app: Flask, content: dict[str, object]) -> None:
    content_path = _site_content_path(app)
    content_path.write_text(
        json.dumps(content, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def _save_site_meta(app: Flask, meta: dict[str, object]) -> None:
    meta_path = _site_meta_path(app)
    meta_path.write_text(
        json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def _load_videos(app: Flask) -> list[dict[str, object]]:
    """Return the video records, newest first, skipping malformed entries."""
    videos_path = _videos_path(app)
    if not videos_path.exists():
        return []

    try:
        data = json.loads(videos_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []

    records = data.get("videos") if isinstance(data, dict) else None
    if not isinstance(records, list):
        return []

    cleaned = []
    for record in records:
        if not isinstance(record, dict):
            continue
        slug = record.get("slug")
        youtube_id = record.get("youtube_id")
        title = record.get("title")
        if not all(isinstance(value, str) and value for value in (slug, youtube_id, title)):
            continue
        cleaned.append(record)
    return cleaned


def _default_gallery_data() -> dict[str, object]:
    return {"images": []}


def _load_gallery_data(app: Flask) -> dict[str, object]:
    gallery_path = _gallery_data_path(app)
    if gallery_path.exists():
        try:
            data = json.loads(gallery_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            data = _default_gallery_data()
    else:
        data = _default_gallery_data()

    images = data.get("images") if isinstance(data, dict) else []
    if not isinstance(images, list):
        images = []

    known = {
        item.get("filename"): item
        for item in images
        if isinstance(item, dict) and isinstance(item.get("filename"), str)
    }
    image_dir = _gallery_images_path(app)
    image_paths = sorted(image_dir.glob("*")) if image_dir.exists() else []
    for path in image_paths:
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".gif", ".webp"}:
            continue
        if path.name not in known:
            images.append(
                {
                    "filename": path.name,
                    "caption": "",
                    "upload_date": datetime.fromtimestamp(
                        path.stat().st_mtime,
                        timezone.utc,
                    ).isoformat(),
                }
            )

    return {"images": images}


def _save_gallery_data(app: Flask, data: dict[str, object]) -> None:
    gallery_path = _gallery_data_path(app)
    gallery_path.parent.mkdir(parents=True, exist_ok=True)
    gallery_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def get_static_file_url(filename: str) -> str:
    return url_for('static', filename=filename)


def _is_sitemap_public(relative_path: str) -> bool:
    """Return whether a static path is worth advertising to crawlers."""
    if relative_path in SITEMAP_EXCLUDED_FILES:
        return False
    return not relative_path.startswith(SITEMAP_EXCLUDED_PREFIXES)


def static_files(app: Flask) -> list[str]:
    """Return the public static file URLs for the sitemap."""
    static_dir = Path(app.root_path) / "static"
    urls = []
    for file_path in static_dir.rglob("*"):
        if file_path.is_file():
            relative_path = file_path.relative_to(static_dir).as_posix()
            if _is_sitemap_public(relative_path):
                urls.append(get_static_file_url(relative_path))
    return urls


def _admin_unauthorized() -> Response:
    return Response(
        "Authentication required.",
        status=401,
        headers={"WWW-Authenticate": 'Basic realm="Admin"'},
        mimetype="text/plain",
    )


def _is_admin_authenticated(request) -> bool:
    auth = request.authorization
    return bool(
        auth
        and auth.type == "basic"
        and auth.username == current_app.config["ADMIN_USERNAME"]
        and auth.password == current_app.config["ADMIN_PASSWORD"]
    )
