from dataclasses import dataclass
from datetime import datetime
import re

from flask import Blueprint, Response, abort, current_app, render_template, request, url_for

from .icons import icon_name_for_url
from .seo import page_graph
from .utils import (
    _load_site_content,
    _load_site_meta,
    _load_videos,
    _page_meta,
    _render_content_markdown,
    _create_robots_txt,
    static_files,
)

pages_bp = Blueprint('pages', __name__)

SLUG_SEGMENT = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# Slugs that would shadow a fixed route, the static directory, or the admin blueprint.
RESERVED_SLUGS = frozenset({
    "admin",
    "api",
    "assets",
    "robots",
    "sitemap",
    "static",
})


@dataclass(frozen=True)
class Page:
    """One public page: the landing page is the empty slug."""

    slug: str
    label: str
    template: str = "page.html"


# The single list every page-aware part of the site reads: routes, navigation, the landing cards,
# the sitemap, and the static export. Add a page here and it exists everywhere.
PAGES = (
    Page(slug="", label="Home", template="index.html"),
    Page(slug="biography", label="Biography"),
    Page(slug="portfolio", label="Portfolio"),
    Page(slug="videos", label="Videos", template="videos.html"),
    Page(slug="contact", label="Contact"),
)

CONTENT_PAGES = tuple(page for page in PAGES if page.slug)


def _validate_pages() -> None:
    seen = set()
    for page in PAGES:
        if page.slug in seen:
            raise RuntimeError(f"Duplicate page slug in PAGES: {page.slug!r}")
        seen.add(page.slug)
        if not page.slug:
            continue
        for segment in page.slug.split("/"):
            if not SLUG_SEGMENT.match(segment):
                raise RuntimeError(f"Invalid page slug in PAGES: {page.slug!r}")
        if page.slug.split("/")[0] in RESERVED_SLUGS:
            raise RuntimeError(f"Reserved page slug in PAGES: {page.slug!r}")


_validate_pages()


def _depth(slug: str) -> int:
    """How many directories deep a slug sits: '' -> 0, 'videos' -> 1, 'videos/x' -> 2."""
    return 0 if not slug else slug.count("/") + 1


def page_href(target_slug: str, current_slug: str) -> str:
    """Relative link from the page at `current_slug` to `target_slug`.

    Relative rather than root-absolute, so the static export works at any host or path prefix.
    """
    prefix = "../" * _depth(current_slug)
    if not target_slug:
        return prefix or "./"
    return f"{prefix}{target_slug}/"


def nav_links(current_slug: str) -> list[dict[str, object]]:
    links: list[dict[str, object]] = [
        {
            "label": page.label,
            "href": page_href(page.slug, current_slug),
            "current": page.slug == current_slug,
            "external": False,
            "icon_only": False,
        }
        for page in PAGES
    ]

    # Social links ride in the navigation after the last page, icon only. The label stays in
    # `aria-label` so the link still has an accessible name.
    social = _load_site_meta(current_app).get("common", {})
    social = social if isinstance(social, dict) else {}
    for link in social.get("social_links", []):
        if not isinstance(link, dict) or not link.get("url"):
            continue
        links.append(
            {
                "label": link.get("label", ""),
                "href": link["url"],
                "current": False,
                "external": True,
                "icon_only": icon_name_for_url(link["url"]) is not None,
            }
        )
    return links


def landing_cards(pages: dict[str, object], current_slug: str = "") -> list[dict[str, str]]:
    cards = []
    for page in CONTENT_PAGES:
        page_data = pages.get(page.slug)
        if not isinstance(page_data, dict):
            continue
        cards.append(
            {
                "label": page.label,
                "title": str(page_data.get("title", page.label)),
                "summary": str(page_data.get("summary", "")),
                "href": page_href(page.slug, current_slug),
            }
        )
    return cards


def _duration_display(value: str) -> str:
    match = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", value or "")
    if not match:
        return ""
    hours, minutes, seconds = (int(part or 0) for part in match.groups())
    if hours:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes}:{seconds:02d}"


def _upload_date_display(value: str) -> str:
    try:
        return datetime.fromisoformat(value).strftime("%d %B %Y").lstrip("0")
    except ValueError:
        return ""


def _clip_text(text: str, limit: int) -> str:
    """Trim at a word boundary, with an ellipsis, so titles and descriptions fit a card."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    head = text[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return f"{head}…"


def _video_canonical(video: dict[str, object]) -> str:
    return url_for("pages.video_watch", slug=video["slug"], _external=True)


def _graph(
    meta: dict[str, str],
    site_meta: dict[str, object],
    extra_nodes: tuple[dict[str, object], ...] = (),
) -> dict[str, object]:
    """Assemble the page-level @graph with absolute image and node URLs."""
    common = site_meta.get("common")
    common = common if isinstance(common, dict) else {}
    open_graph = site_meta.get("open_graph")
    open_graph = open_graph if isinstance(open_graph, dict) else {}
    social = common.get("social_links")
    same_as = [
        str(link["url"])
        for link in (social if isinstance(social, list) else [])
        if isinstance(link, dict) and link.get("url")
    ]
    return page_graph(
        canonical=str(meta["canonical"]),
        title=str(meta["title"]),
        description=str(meta["description"]),
        image_url=url_for("static", filename=meta["image"], _external=True),
        image_width=int(meta["image_width"]),
        image_height=int(meta["image_height"]),
        site_title=str(open_graph.get("site_name") or "Bobby Ludlam"),
        site_description=str(common.get("description", "")),
        same_as=same_as,
        extra_nodes=extra_nodes,
    )


def _video_jsonld(video: dict[str, object], canonical: str) -> dict[str, object]:
    """VideoObject for the watch page.

    Required by Google: name, thumbnailUrl, uploadDate. Recommended, and included here:
    description, duration, embedUrl, creator. Values come from videos.json, never from markup.
    """
    creator = video.get("creator")
    creator = creator if isinstance(creator, dict) else {}
    return {
        "@type": "VideoObject",
        "@id": f"{canonical}#video",
        "name": video["title"],
        "description": video.get("description", ""),
        "thumbnailUrl": [
            url_for(
                "static",
                filename=str(video.get("thumbnail", "")),
                _external=True,
            )
        ],
        "uploadDate": video.get("upload_date", ""),
        "duration": video.get("duration", ""),
        "embedUrl": f"https://www.youtube.com/embed/{video['youtube_id']}",
        "url": canonical,
        "creator": {
            "@type": "Organization",
            "name": creator.get("name", ""),
            "url": creator.get("url", ""),
        },
    }


def _video_meta(video: dict[str, object], canonical: str) -> dict[str, str]:
    thumbnail = str(video.get("thumbnail", "")) or str(
        (_load_site_meta(current_app).get("common") or {}).get("image", "")
    )
    suffix = " | Bobby Ludlam"
    name = _clip_text(str(video["title"]), 60 - len(suffix))
    return {
        "title": f"{name}{suffix}",
        "description": _clip_text(str(video.get("description", "")), 160),
        "image": thumbnail,
        "image_width": 1280,
        "image_height": 720,
        "image_alt": f"{video['title']} video thumbnail",
        "canonical": canonical,
    }


def _video_link(video: dict[str, object], current_slug: str) -> dict[str, str]:
    return {
        "slug": str(video["slug"]),
        "title": str(video.get("title", "")),
        "description": str(video.get("description", "")),
        "href": page_href(f"videos/{video['slug']}", current_slug),
        "upload_date_display": _upload_date_display(str(video.get("upload_date", ""))),
    }


def _featured_video(videos: list[dict[str, object]], current_slug: str) -> dict[str, str] | None:
    for video in videos:
        if video.get("featured"):
            return _video_link(video, current_slug)
    return None


def _timestamp(value: object) -> datetime:
    try:
        return datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return datetime.min


def _video_groups(videos: list[dict[str, object]], current_slug: str) -> list[dict[str, object]]:
    """Non-featured videos grouped by channel, the channel with the newest video first.

    Records arrive newest-first, so appending preserves that order inside each group.
    """
    groups: dict[str, dict[str, object]] = {}
    newest: dict[str, datetime] = {}
    for video in videos:
        if video.get("featured"):
            continue
        creator = video.get("creator")
        creator = creator if isinstance(creator, dict) else {}
        name = str(creator.get("name") or "Other videos")
        group = groups.setdefault(
            name,
            {"name": name, "url": str(creator.get("url", "")), "videos": []},
        )
        group["videos"].append(_video_link(video, current_slug))
        stamp = _timestamp(video.get("upload_date"))
        if name not in newest or stamp > newest[name]:
            newest[name] = stamp

    ordered = sorted(groups.values(), key=lambda group: str(group["name"]))
    ordered.sort(key=lambda group: newest[str(group["name"])], reverse=True)
    return ordered


def _canonical_url(page: Page) -> str:
    if page.slug:
        return url_for(f"pages.page_{page.slug}", _external=True)
    return url_for("pages.index", _external=True)


def _render_landing(site_content: dict[str, object], site_meta: dict[str, object]) -> str:
    page = PAGES[0]
    canonical = _canonical_url(page)
    meta = _page_meta(site_meta, page.slug, canonical)
    return render_template(
        "index.html",
        hero=site_content["hero"],
        cards=landing_cards(site_content["pages"]),
        nav_links=nav_links(page.slug),
        meta=meta,
        graph=_graph(meta, site_meta),
    )


@pages_bp.get("/")
def index() -> str:
    site_content = _render_content_markdown(_load_site_content(current_app))
    return _render_landing(site_content, _load_site_meta(current_app))


def _make_page_view(page: Page):
    def view() -> str:
        site_content = _render_content_markdown(_load_site_content(current_app))
        page_data = site_content["pages"].get(page.slug)
        if not isinstance(page_data, dict):
            abort(404)

        canonical = _canonical_url(page)
        site_meta = _load_site_meta(current_app)
        meta = _page_meta(site_meta, page.slug, canonical)
        context: dict[str, object] = {
            "page": page,
            "page_data": page_data,
            "nav_links": nav_links(page.slug),
            "meta": meta,
            "graph": _graph(meta, site_meta),
        }
        if page.template == "videos.html":
            videos = _load_videos(current_app)
            context["featured"] = _featured_video(videos, page.slug)
            context["video_groups"] = _video_groups(videos, page.slug)
        return render_template(page.template, **context)

    view.__name__ = f"page_{page.slug.replace('/', '_')}"
    view.__doc__ = f"Render the {page.label} page."
    return view


for _page in CONTENT_PAGES:
    pages_bp.add_url_rule(
        f"/{_page.slug}/",
        endpoint=f"page_{_page.slug.replace('/', '_')}",
        view_func=_make_page_view(_page),
    )


@pages_bp.get("/videos/<slug>/")
def video_watch(slug: str) -> str:
    videos = _load_videos(current_app)
    video = next((item for item in videos if item["slug"] == slug), None)
    if video is None:
        abort(404)

    canonical = _video_canonical(video)
    site_meta = _load_site_meta(current_app)
    meta = _video_meta(video, canonical)
    return render_template(
        "video.html",
        page=Page(slug=f"videos/{slug}", label="Videos", template="video.html"),
        video={
            "slug": video["slug"],
            "youtube_id": video["youtube_id"],
            "title": video.get("title", ""),
            "description": video.get("description", ""),
            "notes": video.get("notes", ""),
            "creator": video.get("creator", {}),
            "embed_url": f"https://www.youtube.com/embed/{video['youtube_id']}",
            "duration_display": _duration_display(str(video.get("duration", ""))),
            "upload_date_display": _upload_date_display(
                str(video.get("upload_date", ""))
            ),
        },
        graph=_graph(meta, site_meta, extra_nodes=(_video_jsonld(video, canonical),)),
        videos_href=page_href("videos", f"videos/{slug}"),
        nav_links=nav_links(f"videos/{slug}"),
        meta=meta,
        og_type="video.other",
    )


@pages_bp.get("/robots.txt")
def robots() -> Response:
    return Response(_create_robots_txt(), mimetype="text/plain")


def sitemap_urls(app) -> list[str]:
    """Paths (no host) for every page the site publishes."""
    urls = ["/" if not page.slug else f"/{page.slug}/" for page in PAGES]
    urls += [
        f"/videos/{video['slug']}/" for video in _load_videos(app)
    ]
    return urls


def exportable_pages(app) -> list[tuple[str, str]]:
    """(route, relative output path) for every page the static export must write."""
    entries = []
    for path in sitemap_urls(app):
        relative = f"{path.strip('/')}/index.html" if path.strip("/") else "index.html"
        entries.append((path, relative))
    return entries


@pages_bp.get("/sitemap.xml")
def sitemap() -> Response:
    site_url = request.url_root.rstrip("/")
    entries = [f"{site_url}{path}" for path in sitemap_urls(current_app)]
    entries += [f"{site_url}{file_url}" for file_url in static_files(current_app)]

    sitemap_xml = "".join(
        f"  <url>\n    <loc>{url}</loc>\n  </url>\n" for url in entries
    )
    return Response(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{sitemap_xml}"
        "</urlset>\n",
        mimetype="application/xml",
    )
