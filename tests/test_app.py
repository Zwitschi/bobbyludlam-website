from run import app
import app.utils as app_module
import base64
import json
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent))


def _basic_auth_header(username: str = "admin", password: str = "admin") -> dict[str, str]:
    token = base64.b64encode(
        f"{username}:{password}".encode("utf-8")).decode("ascii")
    return {"Authorization": f"Basic {token}"}


def test_homepage_renders_content() -> None:
    client = app.test_client()

    response = client.get("/")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Bobby Ludlam" in html
    assert "Open Mic Odyssey" in html
    assert "thebobbyludlam" in html
    assert '<a href="https://openmicodyssey.com/" target="_blank" rel="noopener noreferrer">Visit the official website</a>' in html
    assert '<a href="https://www.gofundme.com/f/support-bobby-ludlams-interdimensional-safe-space" target="_blank" rel="noopener noreferrer">Support the project</a>' in html
    assert "#biography" in html
    assert "#portfolio" in html
    assert "#contact" in html
    assert "/static/images/bobby-ludlam-austin-1.jpg" in html
    assert "bobby_ludlam_austin" not in html
    assert "/static/images/safe_space_concept_03.png" in html
    assert '<iframe width="560" height="315" src="https://www.youtube.com/embed/KZcnEGG-WDw?si=HKPK1q2r4E3xFmyZ"' in html
    assert "&lt;iframe" not in html
    content_html = html.split(
        '<section class="content-section"', 1)[1].split("</main>", 1)[0]
    assert "<!--" not in content_html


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
    assert '<nav class="social-nav" aria-label="Social media links">' in html
    assert (
        '<a href="https://social.example/profile" target="_blank" '
        'rel="noopener noreferrer">Custom Social</a>'
    ) in html
    social_nav = html.split('<nav class="social-nav"',
                            1)[1].split("</nav>", 1)[0]
    assert "thebobbyludlam" not in social_nav
    head_html = html.split("</head>", 1)[0]
    jsonld_source = head_html.split(
        '<script type="application/ld+json">', 1)[1].split("</script>", 1)[0]
    jsonld = json.loads(jsonld_source)

    assert jsonld["@context"] == "https://schema.org"
    assert jsonld["@type"] == "Person"
    assert jsonld["name"] == 'Bobby "The Comedian"'
    assert jsonld["description"] == "A creator <and> writer"
    assert jsonld["image"] == "http://localhost/static/images/social-profile.jpg"
    assert jsonld["sameAs"] == ["https://social.example/profile"]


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

    assert response.status_code == 200
    assert "Custom eyebrow" in html
    assert "Custom hero title" in html
    assert "Custom intro copy." in html
    assert "<strong>Rendered from JSON</strong>" in html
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


def test_sitemap_excludes_admin_assets() -> None:
    client = app.test_client()

    response = client.get("/sitemap.xml")
    xml = response.get_data(as_text=True)
    locations = [line.strip() for line in xml.splitlines() if "<loc>" in line]

    assert response.status_code == 200
    assert not any("admin" in line for line in locations), locations
    assert any("/static/css/site.css" in line for line in locations), locations
    assert any("/static/images/" in line for line in locations), locations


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
