"""Structured data for every page.

One `@graph` per page, with three stable nodes and room for page-specific ones:

- `Person`       `#person`   the subject of the site
- `WebSite`      `#website`  the site itself
- `WebPage`      page URL + `#webpage`

The graph is built here, not in the template, because the node ids have to agree with each other and
with the canonical URL the exporter writes.
"""
from urllib.parse import urlsplit

SCHEMA = "https://schema.org"


def _origin(canonical: str) -> str:
    parts = urlsplit(canonical)
    return f"{parts.scheme}://{parts.netloc}"


def page_graph(
    *,
    canonical: str,
    title: str,
    description: str,
    image_url: str,
    image_width: int,
    image_height: int,
    site_title: str,
    site_description: str,
    same_as: list[str] | None = None,
    extra_nodes: tuple[dict[str, object], ...] = (),
) -> dict[str, object]:
    origin = _origin(canonical)
    person_id = f"{origin}/#person"
    website_id = f"{origin}/#website"
    page_id = f"{canonical}#webpage"

    person: dict[str, object] = {
        "@type": "Person",
        "@id": person_id,
        "name": site_title,
        "description": site_description,
        "url": f"{origin}/",
        "image": {
            "@type": "ImageObject",
            "url": image_url,
            "width": image_width,
            "height": image_height,
        },
    }
    if same_as:
        person["sameAs"] = same_as

    website = {
        "@type": "WebSite",
        "@id": website_id,
        "url": f"{origin}/",
        "name": site_title,
        "publisher": {"@id": person_id},
        "inLanguage": "en",
    }

    webpage = {
        "@type": "WebPage",
        "@id": page_id,
        "url": canonical,
        "name": title,
        "description": description,
        "isPartOf": {"@id": website_id},
        "about": {"@id": person_id},
        "primaryImageOfPage": {
            "@type": "ImageObject",
            "url": image_url,
            "width": image_width,
            "height": image_height,
        },
        "inLanguage": "en",
    }

    nodes: list[dict[str, object]] = [person, website, webpage]
    for node in extra_nodes:
        nodes.append({**node, "isPartOf": {"@id": page_id}})

    return {"@context": SCHEMA, "@graph": nodes}
