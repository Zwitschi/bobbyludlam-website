from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from run import app
from app.pages import exportable_pages


def _relativize_static_urls(html: str, prefix: str = "") -> str:
    """Turn root-absolute asset links into links relative to the page's own directory.

    A page at the site root needs `static/...`, a page one directory down needs `../static/...`.
    Only the quoted leading `/static/` is rewritten, so absolute URLs built with `_external=True`
    (og:image, JSON-LD) keep their host.
    """
    return html.replace('"/static/', f'"{prefix}static/')


def generate_static_site(
    output_dir: Path | str = "build",
    *,
    site_url: str = "https://bobbyludlam.com",
    clean: bool = True,
) -> Path:
    output_path = Path(output_dir)

    if clean and output_path.exists():
        shutil.rmtree(output_path)

    output_path.mkdir(parents=True, exist_ok=True)

    client = app.test_client()

    for route, relative_path in exportable_pages(app):
        response = client.get(route, base_url=site_url)
        page_html = response.get_data(as_text=True)
        # One directory of depth needs one "../" in front of every asset link.
        depth = len(Path(relative_path).parts) - 1
        prefix = "../" * depth
        target = output_path / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            _relativize_static_urls(page_html, prefix),
            encoding="utf-8",
        )

    for route, filename in {
        "/robots.txt": "robots.txt",
        "/sitemap.xml": "sitemap.xml",
    }.items():
        response = client.get(route, base_url=site_url)
        (output_path / filename).write_text(
            response.get_data(as_text=True),
            encoding="utf-8",
        )

    static_source = Path(app.root_path) / "static"
    static_target = output_path / "static"
    shutil.copytree(static_source, static_target, dirs_exist_ok=True)

    (output_path / ".nojekyll").write_text("", encoding="utf-8")

    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a static export of the Bobby Ludlam website."
    )
    parser.add_argument(
        "--output",
        default="build",
        type=Path,
        help="Directory to write the static site into.",
    )
    parser.add_argument(
        "--site-url",
        default="https://bobbyludlam.com",
        help="Base URL used for the sitemap and for absolute metadata URLs.",
    )
    parser.add_argument(
        "--no-clean",
        action="store_true",
        help="Keep existing files in the output directory.",
    )
    args = parser.parse_args()

    generate_static_site(
        args.output,
        site_url=args.site_url,
        clean=not args.no_clean,
    )


if __name__ == "__main__":
    main()
