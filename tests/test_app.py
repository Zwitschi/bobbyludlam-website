from run import app
import app.utils as app_module
import base64
from datetime import datetime
import re
from urllib.parse import urlparse

import pytest
import json
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent))


def _basic_auth_header(username: str = "admin", password: str = "admin") -> dict[str, str]:
    token = base64.b64encode(
        f"{username}:{password}".encode("utf-8")).decode("ascii")
    return {"Authorization": f"Basic {token}"}


def test_homepage_renders_landing_page() -> None:
    client = app.test_client()

    response = client.get("/")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Bobby Ludlam" in html
    assert "thebobbyludlam" in html
    assert '<a class="landing-card" href="biography/">' in html
    assert '<a class="landing-card" href="portfolio/">' in html
    assert '<a class="landing-card" href="contact/">' in html
    assert "/static/images/social/default.jpg" in html
    assert "bobby_ludlam_austin" not in html
    assert "#portfolio" not in html
    assert '<section class="content-section"' not in html


def test_section_pages_render_their_own_sections() -> None:
    client = app.test_client()

    portfolio = client.get("/portfolio/").get_data(as_text=True)
    biography = client.get("/biography/").get_data(as_text=True)
    contact = client.get("/contact/").get_data(as_text=True)

    assert "Open Mic Odyssey" in portfolio
    assert (
        '<a href="https://openmicodyssey.com/" target="_blank" rel="noopener noreferrer">'
        "Visit the official website</a>"
    ) in portfolio
    assert (
        '<a href="https://www.gofundme.com/f/support-bobby-ludlams-interdimensional-safe-space"'
        ' target="_blank" rel="noopener noreferrer">Support the project</a>'
    ) in portfolio
    assert (
        '<iframe width="560" height="315" src="https://www.youtube.com/embed/KZcnEGG-WDw'
    ) in portfolio
    assert "&lt;iframe" not in portfolio
    assert "/static/images/safe_space_concept_03.png" in portfolio
    main_html = portfolio.split("<main>", 1)[1].split("</main>", 1)[0]
    assert "<!--" not in main_html
    assert "Austin-based stand-up comedian" in biography
    assert "Contact Bobby" in contact


def test_site_navigation_links_pages_relatively() -> None:
    client = app.test_client()

    home = client.get("/").get_data(as_text=True)
    biography = client.get("/biography/").get_data(as_text=True)

    assert 'href="biography/"' in home
    assert 'href="portfolio/"' in home
    assert 'href="../portfolio/"' in biography
    assert 'href="../contact/"' in biography
    assert 'aria-current="page"' in biography


def test_bing_site_verification_tag_is_on_every_page() -> None:
    client = app.test_client()

    for path in ("/", "/biography/", "/portfolio/", "/videos/", "/contact/"):
        html = client.get(path).get_data(as_text=True)
        assert (
            '<meta name="msvalidate.01" content="7141B043C1C90CDF97C9FF69F0080B25" />'
            in html
        ), path


def test_pages_have_unique_titles_and_canonical_urls() -> None:
    client = app.test_client()

    titles = {}
    for path in ("/", "/biography/", "/portfolio/", "/contact/"):
        html = client.get(path).get_data(as_text=True)
        title = html.split("<title>", 1)[1].split("</title>", 1)[0].strip()
        titles[path] = title
        assert f'<link rel="canonical" href="http://localhost{path}" />' in html, path

    assert len(set(titles.values())) == len(titles), titles


def test_homepage_renders_social_links_from_common_metadata(tmp_path, monkeypatch) -> None:
    meta_file = tmp_path / "siteMeta.json"
    meta_file.write_text(
        json.dumps(
            {
                "common": {
                    "title": "Bobby \"The Comedian\"",
                    "description": "A creator <and> writer",
                    "image": "images/social-profile.jpg",
                    "social_links": [
                        {
                            "label": "Custom Social",
                            "url": "https://social.example/profile",
                        }
                    ]
                }
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(app_module, "_site_meta_path", lambda _: meta_file)

    response = app.test_client().get("/")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert 'aria-label="Site sections"' in html
    nav = html.split('<nav class="site-nav section-nav"', 1)[1].split("</nav>", 1)[0]
    assert 'href="https://social.example/profile"' in nav
    assert "Custom Social" in nav
    assert 'class="icon"' not in nav
    assert 'href="https://social.example/profile"' in nav
    assert 'target="_blank"' in nav
    head_html = html.split("</head>", 1)[0]
    jsonld_source = head_html.split(
        '<script type="application/ld+json">', 1)[1].split("</script>", 1)[0]
    graph = json.loads(jsonld_source)

    assert graph["@context"] == "https://schema.org"
    nodes = {node["@type"]: node for node in graph["@graph"]}
    assert set(nodes) == {"Person", "WebSite", "WebPage"}
    assert nodes["Person"]["name"] == "Bobby Ludlam"
    assert nodes["WebSite"]["publisher"] == {"@id": nodes["Person"]["@id"]}
    assert nodes["WebPage"]["description"] == "A creator <and> writer"
    assert nodes["WebPage"]["isPartOf"] == {"@id": nodes["WebSite"]["@id"]}
    assert nodes["Person"]["sameAs"] == ["https://social.example/profile"]
    assert nodes["Person"]["image"]["url"] == (
        "http://localhost/static/images/social-profile.jpg")


def test_site_meta_drops_legacy_duplicate_fields() -> None:
    prepared = app_module._prepare_site_meta(
        {
            "title": "Legacy title",
            "description": "Legacy description",
            "image": "legacy.jpg",
            "open_graph": {
                "type": "website",
                "site_name": "Bobby Ludlam",
                "title": "Legacy OG title",
                "description": "Legacy OG description",
                "image": "legacy-og.jpg",
            },
            "twitter": {
                "card": "summary_large_image",
                "title": "Legacy Twitter title",
                "description": "Legacy Twitter description",
                "image": "legacy-twitter.jpg",
            },
            "jsonld": {
                "@context": "https://schema.org",
                "@type": "Person",
                "name": "Legacy JSON-LD name",
                "description": "Legacy JSON-LD description",
                "image": "legacy-jsonld.jpg",
                "sameAs": ["https://example.com/old-profile"],
            },
        }
    )

    assert not {"title", "description", "image"} & prepared.keys()
    assert not {"title", "description",
                "image"} & prepared["open_graph"].keys()
    assert not {"title", "description", "image"} & prepared["twitter"].keys()
    assert not {"name", "description", "image",
                "sameAs"} & prepared["jsonld"].keys()
    assert prepared["open_graph"]["site_name"] == "Bobby Ludlam"
    assert prepared["twitter"]["card"] == "summary_large_image"


def test_homepage_renders_hero_content_from_json(tmp_path, monkeypatch) -> None:
    content_file = tmp_path / "siteContent.json"
    content_file.write_text(
        json.dumps(
            {
                "hero": {
                    "eyebrow": "Custom eyebrow",
                    "title": "Custom hero title",
                    "intro": "Custom intro copy.",
                },
                "biography": {
                    "title": "Biography",
                    "sections": [
                        {
                            "heading": "Markdown check",
                            "blocks": [
                                {
                                    "type": "paragraph",
                                    "segments": [
                                        {
                                            "type": "text",
                                            "text": "**Rendered from JSON**",
                                        }
                                    ],
                                }
                            ],
                        }
                    ],
                },
                "portfolio": {"title": "Portfolio", "sections": []},
                "contact": {"title": "Contact", "sections": []},
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(app_module, "_site_content_path",
                        lambda _: content_file)

    client = app.test_client()

    response = client.get("/")
    html = response.get_data(as_text=True)
    biography = client.get("/biography/").get_data(as_text=True)

    assert response.status_code == 200
    assert "Custom eyebrow" in html
    assert "Custom hero title" in html
    assert "Custom intro copy." in html
    assert "<strong>Rendered from JSON</strong>" in biography
    assert "<strong>Rendered from JSON</strong>" not in html
    assert '#hero' not in html
    assert '>Hero<' not in html


def test_homepage_renders_footer_from_site_meta(tmp_path, monkeypatch) -> None:
    meta_file = tmp_path / "siteMeta.json"
    meta_file.write_text(
        json.dumps(
            {
                "title": "Bobby Ludlam | Austin Comedian, Writer & Artist",
                "description": "Meta description",
                "keywords": ["Bobby Ludlam"],
                "common": {
                    "title": "Bobby Ludlam | Austin Comedian, Writer & Artist",
                    "description": "Meta description",
                    "image": "images/bobby-ludlam-austin-1.jpg",
                    "social_links": [
                        {
                            "label": "Instagram",
                            "url": "https://www.instagram.com/thebobbyludlam/",
                        }
                    ],
                },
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
                    "summary": "Custom footer summary.",
                    "links": [
                        {
                            "label": "Custom Instagram",
                            "url": "https://example.com/instagram"
                        },
                        {
                            "label": "Custom Site",
                            "url": "https://example.com/site"
                        }
                    ],
                    "copyright_year": 2030,
                    "credit": {
                        "label": "Custom Credit",
                        "url": "https://example.com/credit",
                        "text": "custom credit text"
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(app_module, "_site_meta_path", lambda _: meta_file)

    client = app.test_client()
    response = client.get("/")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Custom footer summary." in html
    assert "Custom Instagram" in html
    assert "https://example.com/instagram" in html
    assert "Custom Site" in html
    assert "https://example.com/site" in html
    assert "&copy; 2030" in html
    assert "Custom Credit" in html
    assert "custom credit text" in html


def test_admin_preview_ignores_hero_as_page_section() -> None:
    client = app.test_client()
    payload = {
        "hero": {
            "eyebrow": "Preview eyebrow",
            "title": "Preview title",
            "intro": "Preview intro",
        },
        "biography": {"title": "Biography", "sections": []},
        "portfolio": {"title": "Portfolio", "sections": []},
        "contact": {"title": "Contact", "sections": []},
    }

    response = client.post(
        "/admin/preview",
        data=json.dumps(payload),
        content_type="application/json",
        headers=_basic_auth_header(),
    )
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Preview eyebrow" in html
    assert "Preview title" in html
    assert "Preview intro" in html
    assert '#hero' not in html
    assert '>Hero<' not in html


def test_robots_txt_disallows_indexing() -> None:
    client = app.test_client()

    response = client.get("/robots.txt")

    assert response.status_code == 200
    assert response.mimetype == "text/plain"
    assert response.get_data(as_text=True) == "User-agent: *\nAllow: /\n"


def test_sitemap_lists_homepage() -> None:
    client = app.test_client()

    response = client.get("/sitemap.xml")
    xml = response.get_data(as_text=True)

    assert response.status_code == 200
    assert response.mimetype == "application/xml"
    assert "<loc>http://localhost/</loc>" in xml


def test_sitemap_lists_pages_only() -> None:
    from app.pages import PAGES

    client = app.test_client()

    response = client.get("/sitemap.xml")
    xml = response.get_data(as_text=True)
    locations = [line.strip() for line in xml.splitlines() if "<loc>" in line]

    assert response.status_code == 200
    assert locations
    assert not any("/static/" in line for line in locations), locations
    assert len(locations) == len(PAGES) + len(app_module._load_videos(app))


def test_video_watch_page_has_videoobject_structured_data() -> None:
    html = app.test_client().get(
        "/videos/he-forgot-he-got-shot/").get_data(as_text=True)
    blocks = [
        json.loads(block)
        for block in re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    ]
    nodes = [node for block in blocks for node in block.get("@graph", [block])]
    assert all(node.get("@id") for node in nodes), nodes
    video = next(node for node in nodes if node.get("@type") == "VideoObject")
    page_node = next(node for node in nodes if node.get("@type") == "WebPage")
    assert video["isPartOf"] == {"@id": page_node["@id"]}

    assert video["name"]
    assert video["thumbnailUrl"][0].startswith("http")
    datetime.fromisoformat(video["uploadDate"])
    assert re.fullmatch(r"PT(?:\d+H)?(?:\d+M)?(?:\d+S)?", video["duration"])
    assert video["embedUrl"].startswith("https://www.youtube.com/embed/")
    assert video["description"]
    assert video["creator"]["name"]


def test_video_watch_page_embeds_player_without_a_facade() -> None:
    html = app.test_client().get(
        "/videos/he-forgot-he-got-shot/").get_data(as_text=True)
    iframe = re.search(r"<iframe[^>]+>", html)

    assert iframe, "the player must be in the server-rendered HTML"
    markup = iframe.group(0)
    src = re.search(r'src="([^"]+)"', markup).group(1)
    assert src.startswith("https://www.youtube.com/embed/KZcnEGG-WDw")
    assert "#" not in src
    assert 'title="' in markup
    assert "allowfullscreen" in markup
    assert "autoplay" not in src


def test_video_thumbnail_is_committed() -> None:
    thumbnail = (
        Path(app.root_path) / "static" / "images" / "videos"
        / "he-forgot-he-got-shot.jpg"
    )

    assert thumbnail.exists()
    assert thumbnail.stat().st_size > 10_000


def test_videos_index_links_the_watch_page() -> None:
    html = app.test_client().get("/videos/").get_data(as_text=True)

    assert 'href="../videos/he-forgot-he-got-shot/"' in html
    assert "He Forgot He Got Shot" in html


def test_sitemap_lists_pages_and_videos() -> None:
    xml = app.test_client().get("/sitemap.xml").get_data(as_text=True)

    assert "<loc>http://localhost/videos/</loc>" in xml
    assert "<loc>http://localhost/videos/he-forgot-he-got-shot/</loc>" in xml
    assert "<loc>http://localhost/biography/</loc>" in xml


def test_landing_hero_shows_the_portrait() -> None:
    client = app.test_client()

    home = client.get("/").get_data(as_text=True)
    biography = client.get("/biography/").get_data(as_text=True)

    assert 'class="hero-image"' in home
    assert "/static/images/hero-portrait.jpg" in home
    assert "/static/images/social/default.jpg" in home
    assert 'alt="Bobby Ludlam, mohawk and sunglasses, in Austin, Texas"' in home
    assert 'class="hero-image"' not in biography


def test_every_video_record_is_complete() -> None:
    videos = app_module._load_videos(app)
    slugs = [video["slug"] for video in videos]

    assert videos, "videos.json must not be empty"
    assert len(slugs) == len(set(slugs))

    for video in videos:
        assert video["youtube_id"], video["slug"]
        assert video["title"], video["slug"]
        datetime.fromisoformat(video["upload_date"])
        assert re.fullmatch(r"PT(?:\d+H)?(?:\d+M)?(?:\d+S)?", video["duration"])
        assert video["creator"]["name"]
        assert video["creator"]["url"].startswith("https://")
        thumbnail = Path(app.root_path) / "static" / video["thumbnail"]
        assert thumbnail.exists(), video["thumbnail"]
        assert thumbnail.stat().st_size > 5_000, video["thumbnail"]


def test_video_groups_put_the_newest_channel_first() -> None:
    from app.pages import _video_groups

    videos = app_module._load_videos(app)
    groups = _video_groups(videos, "videos")
    stamps = [group["videos"][0]["upload_date_display"] for group in groups]

    newest: dict[str, datetime] = {}
    for video in videos:
        if video.get("featured"):
            continue
        name = str((video.get("creator") or {}).get("name") or "Other videos")
        stamp = datetime.fromisoformat(video["upload_date"])
        newest[name] = max(newest.get(name, stamp), stamp)
    ordered = [newest[str(group["name"])] for group in groups]

    assert ordered == sorted(ordered, reverse=True), stamps


def test_videos_index_lists_every_video() -> None:
    videos = app_module._load_videos(app)
    html = app.test_client().get("/videos/").get_data(as_text=True)

    links = re.findall(r'href="\.\./videos/([a-z0-9-]+)/"', html)
    assert len(links) == len(videos)
    assert len(set(links)) == len(links)
    for video in videos:
        assert video["slug"] in links


def test_brand_icons_sit_on_brand_links_only() -> None:
    html = app.test_client().get("/").get_data(as_text=True)
    icons = re.findall(
        r'<svg class="icon"[^>]*><path d="([^"]{8,})"', html)

    # Instagram in the header social row and again in the footer.
    assert len(icons) == 2, icons
    assert all(path.startswith("M7.0301") for path in icons)
    footer = html.split("<footer", 1)[1]
    assert "bobbyludlam.com</a" in footer
    assert "openmicodyssey" not in footer


def test_admin_stylesheet_is_flat_and_uses_site_tokens() -> None:
    static = Path(app.root_path) / "static" / "css"
    site = (static / "site.css").read_text(encoding="utf-8")
    admin = (static / "admin.css").read_text(encoding="utf-8")

    for banned in (
        "linear-gradient",
        "radial-gradient",
        "box-shadow",
        "text-shadow",
        "@keyframes",
        "999px",
    ):
        assert banned not in admin, banned

    defined = set(re.findall(r"(--[a-z-]+):", site)) | set(
        re.findall(r"(--[a-z-]+):", admin))
    used = set(re.findall(r"var\((--[a-z-]+)\)", admin))
    assert used <= defined, sorted(used - defined)


def test_icon_style_is_defined_in_the_stylesheet() -> None:
    # The templates emit <svg class="icon">, so the stylesheet has to paint and size it.
    # Without this rule an SVG falls back to solid black at its default size.
    css = (
        Path(app.root_path) / "static" / "css" / "site.css"
    ).read_text(encoding="utf-8")

    assert ".icon {" in css
    block = css.split(".icon {", 1)[1].split("}", 1)[0]
    assert "fill: currentColor" in block
    assert "width: 1em" in block
    assert "height: 1em" in block


def test_instagram_rides_in_the_nav_after_contact() -> None:
    html = app.test_client().get("/").get_data(as_text=True)
    nav = html.split('<nav class="site-nav section-nav"',
                    1)[1].split("</nav>", 1)[0]

    assert nav.index(">Contact</a") < nav.index('aria-label="Instagram"')
    assert 'aria-label="Instagram"' in nav
    assert 'title="Instagram"' in nav
    assert nav.count('class="icon"') == 1

    # icon-only link: the label lives in aria-label, nothing visible inside the anchor
    instagram = nav.split('aria-label="Instagram"', 1)[1].split("</a>", 1)[0]
    assert ">Instagram<" not in instagram


def test_contact_page_shows_the_instagram_mark() -> None:
    html = app.test_client().get("/contact/").get_data(as_text=True)
    main = html.split("<main>", 1)[1].split("</main>", 1)[0]

    assert 'class="icon"' in main
    assert "M7.0301" in main
    assert "thebobbyludlam" in main


def test_youtube_icon_on_channel_links() -> None:
    client = app.test_client()

    videos = client.get("/videos/").get_data(as_text=True)
    channel_links = re.findall(r'class="channel-link"', videos)
    assert len(channel_links) >= 4
    # one YouTube glyph per channel heading
    assert videos.count("M23.498") == len(channel_links)

    watch = client.get("/videos/he-forgot-he-got-shot/").get_data(as_text=True)
    assert "channel-link" in watch
    assert "M23.498" in watch


META_TAG = re.compile(
    r'<meta\s+(?:property|name)="([^"]+)"\s+content="([^"]*)"\s*/?>', re.I | re.S)


def _jpeg_dimensions(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()
    index = 2
    while index < len(data) - 9:
        if data[index] != 0xFF:
            index += 1
            continue
        marker = data[index + 1]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3):
            height = int.from_bytes(data[index + 5:index + 7], "big")
            width = int.from_bytes(data[index + 7:index + 9], "big")
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            index += 2
            continue
        segment = int.from_bytes(data[index + 2:index + 4], "big")
        index += 2 + segment
    return None


@pytest.mark.parametrize("path", [
    "/",
    "/biography/",
    "/portfolio/",
    "/videos/",
    "/videos/he-forgot-he-got-shot/",
    "/contact/",
])
def test_every_page_ships_a_complete_social_card(path: str) -> None:
    html = app.test_client().get(path).get_data(as_text=True)
    metas = {m.group(1): m.group(2) for m in META_TAG.finditer(html)}

    required = (
        "og:title", "og:description", "og:type", "og:site_name", "og:locale",
        "og:url", "og:image", "og:image:secure_url", "og:image:type",
        "og:image:width", "og:image:height", "og:image:alt",
        "twitter:card", "twitter:title", "twitter:description",
        "twitter:image", "twitter:image:alt",
    )
    for key in required:
        assert metas.get(key), f"{path} is missing {key}"

    canonical = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    assert canonical and canonical.group(1) == metas["og:url"]
    assert metas["og:url"].startswith("http")
    assert metas["og:image"].startswith("http")
    assert metas["og:image"] == metas["og:image:secure_url"]

    assert len(metas["og:title"]) <= 60, metas["og:title"]
    assert 50 <= len(metas["og:description"]) <= 160, metas["og:description"]
    assert metas["og:image:alt"]
    assert metas["twitter:image:alt"] == metas["og:image:alt"]

    relative = urlparse(metas["og:image"]).path.removeprefix("/static/")
    card = Path(app.root_path) / "static" / relative
    assert card.exists(), card
    assert _jpeg_dimensions(card) == (
        int(metas["og:image:width"]), int(metas["og:image:height"])), card


def test_video_page_metadata_fits_a_card() -> None:
    from app.pages import _video_meta

    for video in app_module._load_videos(app):
        meta = _video_meta(video, "http://localhost/videos/x/")
        assert len(meta["title"]) <= 60, meta["title"]
        assert meta["title"].endswith("| Bobby Ludlam")
        assert 40 <= len(meta["description"]) <= 160, meta["description"]


def test_unknown_page_slug_returns_404() -> None:
    client = app.test_client()

    response = client.get("/nothing-here/")

    assert response.status_code == 404


def test_page_registry_rejects_reserved_and_duplicate_slugs(monkeypatch) -> None:
    from app import pages as pages_module

    monkeypatch.setattr(
        pages_module,
        "PAGES",
        (pages_module.Page(slug="admin", label="Admin"),),
    )
    with pytest.raises(RuntimeError):
        pages_module._validate_pages()

    monkeypatch.setattr(
        pages_module,
        "PAGES",
        (
            pages_module.Page(slug="about", label="About"),
            pages_module.Page(slug="about", label="About again"),
        ),
    )
    with pytest.raises(RuntimeError):
        pages_module._validate_pages()


def test_admin_routes_exist() -> None:
    client = app.test_client()

    headers = _basic_auth_header()
    dashboard = client.get("/admin/meta", headers=headers)
    page_edit = client.get("/admin/biography", headers=headers)

    assert dashboard.status_code == 200
    assert "Admin Dashboard" in dashboard.get_data(as_text=True)
    assert "Admin Nav" in dashboard.get_data(as_text=True)
    assert 'class="admin-layout"' in dashboard.get_data(as_text=True)
    assert 'class="admin-sidebar panel"' in dashboard.get_data(as_text=True)
    assert 'class="admin-main"' in dashboard.get_data(as_text=True)
    assert 'class="panel admin-preview-column"' in dashboard.get_data(
        as_text=True)
    assert 'href="#admin-meta"' in dashboard.get_data(as_text=True)
    assert 'href="#admin-open-graph"' in dashboard.get_data(as_text=True)
    assert 'href="#admin-twitter"' not in dashboard.get_data(as_text=True)
    assert 'href="#admin-jsonld"' in dashboard.get_data(as_text=True)
    assert 'href="#admin-footer"' in dashboard.get_data(as_text=True)
    assert "initial_meta_json" in dashboard.get_data(as_text=True)
    assert "common_title" in dashboard.get_data(as_text=True)
    assert 'id="common_social_links"' in dashboard.get_data(as_text=True)
    assert "footer_summary" in dashboard.get_data(as_text=True)
    assert "JSON-LD" in dashboard.get_data(as_text=True)
    assert 'id="admin-open-graph"' in dashboard.get_data(as_text=True)
    assert 'id="admin-jsonld"' in dashboard.get_data(as_text=True)
    assert page_edit.status_code == 200


def test_admin_routes_require_auth() -> None:
    client = app.test_client()

    dashboard = client.get("/admin/")
    save = client.post("/admin/save", data={"content_json": "{}"})

    assert dashboard.status_code == 401
    assert save.status_code == 401


def test_admin_save_updates_json_content(tmp_path, monkeypatch) -> None:
    content_file = tmp_path / "siteContent.json"
    meta_file = tmp_path / "siteMeta.json"
    initial_content = {
        "biography": {"title": "Biography", "sections": []},
        "portfolio": {"title": "Portfolio", "sections": []},
        "contact": {"title": "Contact", "sections": []},
    }
    initial_meta = {"title": "Initial title"}
    updated_content = {
        "biography": {"title": "Bio Updated", "sections": []},
        "portfolio": {"title": "Portfolio", "sections": []},
        "contact": {"title": "Contact", "sections": []},
    }
    updated_meta = {"title": "Updated title",
                    "footer": {"summary": "Updated footer"}}
    content_file.write_text(json.dumps(initial_content), encoding="utf-8")
    meta_file.write_text(json.dumps(initial_meta), encoding="utf-8")
    monkeypatch.setattr(app_module, "_site_content_path",
                        lambda _: content_file)
    monkeypatch.setattr(app_module, "_site_meta_path",
                        lambda _: meta_file)

    client = app.test_client()
    response = client.post(
        "/admin/save",
        data={
            "content_json": json.dumps(updated_content),
            "meta_json": json.dumps(updated_meta),
        },
        headers=_basic_auth_header(),
    )

    assert response.status_code == 200
    assert "Content and metadata saved." in response.get_data(as_text=True)
    assert json.loads(content_file.read_text(
        encoding="utf-8")) == updated_content
    assert json.loads(meta_file.read_text(
        encoding="utf-8")) == updated_meta


def test_admin_save_rejects_invalid_meta_json(tmp_path, monkeypatch) -> None:
    content_file = tmp_path / "siteContent.json"
    meta_file = tmp_path / "siteMeta.json"
    initial_content = {
        "biography": {"title": "Biography", "sections": []},
        "portfolio": {"title": "Portfolio", "sections": []},
        "contact": {"title": "Contact", "sections": []},
    }
    initial_meta = {"title": "Initial title"}
    content_file.write_text(json.dumps(initial_content), encoding="utf-8")
    meta_file.write_text(json.dumps(initial_meta), encoding="utf-8")
    monkeypatch.setattr(app_module, "_site_content_path",
                        lambda _: content_file)
    monkeypatch.setattr(app_module, "_site_meta_path",
                        lambda _: meta_file)

    client = app.test_client()
    response = client.post(
        "/admin/save",
        data={
            "content_json": json.dumps(initial_content),
            "meta_json": "{bad-json}",
        },
        headers=_basic_auth_header(),
    )

    assert response.status_code == 400
    assert "Invalid metadata JSON:" in response.get_data(as_text=True)
    assert json.loads(meta_file.read_text(encoding="utf-8")) == initial_meta


def test_admin_save_rejects_invalid_json(tmp_path, monkeypatch) -> None:
    content_file = tmp_path / "siteContent.json"
    initial_content = {
        "biography": {"title": "Biography", "sections": []},
        "portfolio": {"title": "Portfolio", "sections": []},
        "contact": {"title": "Contact", "sections": []},
    }
    content_file.write_text(json.dumps(initial_content), encoding="utf-8")
    monkeypatch.setattr(app_module, "_site_content_path",
                        lambda _: content_file)

    client = app.test_client()
    response = client.post(
        "/admin/save",
        data={"content_json": "{bad-json}"},
        headers=_basic_auth_header(),
    )

    assert response.status_code == 400
    assert "Invalid JSON:" in response.get_data(as_text=True)
    assert json.loads(content_file.read_text(
        encoding="utf-8")) == initial_content


def test_admin_preview_requires_auth() -> None:
    client = app.test_client()

    response = client.post(
        "/admin/preview",
        data=json.dumps({"biography": {"title": "Bio", "sections": []}}),
        content_type="application/json",
    )

    assert response.status_code == 401


def test_admin_preview_renders_html() -> None:
    client = app.test_client()
    payload = {
        "biography": {
            "title": "Biography",
            "sections": [
                {
                    "heading": "Preview Section",
                    "blocks": [
                        {
                            "type": "paragraph",
                            "segments": [{"type": "text", "text": "Preview text content."}],
                        }
                    ],
                }
            ],
        },
        "portfolio": {"title": "Portfolio", "sections": []},
        "contact": {"title": "Contact", "sections": []},
    }

    response = client.post(
        "/admin/preview",
        data=json.dumps(payload),
        content_type="application/json",
        headers=_basic_auth_header(),
    )
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert response.mimetype == "text/html"
    assert "Preview Section" in html
    assert "Preview text content." in html


def test_admin_preview_rejects_invalid_json() -> None:
    client = app.test_client()

    response = client.post(
        "/admin/preview",
        data="not-json-at-all",
        content_type="application/json",
        headers=_basic_auth_header(),
    )

    assert response.status_code == 400


def test_admin_preview_rejects_non_object_root() -> None:
    client = app.test_client()

    response = client.post(
        "/admin/preview",
        data=json.dumps([1, 2, 3]),
        content_type="application/json",
        headers=_basic_auth_header(),
    )

    assert response.status_code == 400


def test_admin_save_rejects_non_object_root(tmp_path, monkeypatch) -> None:
    content_file = tmp_path / "siteContent.json"
    initial_content = {
        "biography": {"title": "Biography", "sections": []},
    }
    content_file.write_text(json.dumps(initial_content), encoding="utf-8")
    monkeypatch.setattr(app_module, "_site_content_path",
                        lambda _: content_file)

    client = app.test_client()
    response = client.post(
        "/admin/save",
        data={"content_json": json.dumps([1, 2, 3])},
        headers=_basic_auth_header(),
    )

    assert response.status_code == 400
    assert json.loads(content_file.read_text(
        encoding="utf-8")) == initial_content
