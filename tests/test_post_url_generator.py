"""Tests for static blog detail URL generation."""

import json
from pathlib import Path

from app.services.content_loader import ContentLoader
from app.services.post_url_generator import iter_post_detail_urls


def write_post(directory: Path, metadata: dict, bodies: dict[str, str]) -> None:
    """Create a post fixture with its metadata and localized Markdown files."""
    directory.mkdir(parents=True)
    (directory / "post.json").write_text(json.dumps(metadata), encoding="utf-8")
    for filename, body in bodies.items():
        (directory / filename).write_text(body, encoding="utf-8")


def test_generator_yields_only_locales_with_non_empty_content(tmp_path: Path) -> None:
    content_root = tmp_path / "content"
    post_directory = content_root / "posts" / "localized-post"
    metadata = {
        "id": "localized-post",
        "status": "published",
        "slug": {"en": "localized-post", "pt-br": "artigo-localizado"},
        "content_files": {"en": "en.md", "pt-br": "pt-br.md"},
    }
    write_post(post_directory, metadata, {"en.md": "  \n", "pt-br.md": "Texto publicado."})

    urls = list(iter_post_detail_urls(ContentLoader(content_root)))

    assert urls == [("main.post_detail_pt_br", {"slug": "artigo-localizado"})]


def test_generator_skips_drafts_and_posts_without_content(tmp_path: Path) -> None:
    content_root = tmp_path / "content"
    write_post(
        content_root / "posts" / "draft",
        {
            "id": "draft",
            "status": "draft",
            "slug": {"en": "draft", "pt-br": "rascunho"},
            "content_files": {"en": "en.md", "pt-br": "pt-br.md"},
        },
        {"en.md": "Draft content", "pt-br.md": "Conteúdo de rascunho"},
    )
    write_post(
        content_root / "posts" / "empty-post",
        {
            "id": "empty-post",
            "status": "published",
            "slug": {"en": "empty-post", "pt-br": "post-vazio"},
            "content_files": {"en": "en.md", "pt-br": "pt-br.md"},
        },
        {"en.md": "", "pt-br.md": " \n "},
    )

    urls = list(iter_post_detail_urls(ContentLoader(content_root)))

    assert urls == []


def test_generator_supports_both_non_empty_languages(tmp_path: Path) -> None:
    content_root = tmp_path / "content"
    write_post(
        content_root / "posts" / "bilingual",
        {
            "id": "bilingual",
            "status": "published",
            "slug": {"en": "bilingual-post", "pt-br": "artigo-bilingue"},
            "content_files": {"en": "en.md", "pt-br": "pt-br.md"},
        },
        {"en.md": "English body", "pt-br.md": "Texto em português"},
    )

    urls = list(iter_post_detail_urls(ContentLoader(content_root)))

    assert urls == [
        ("main.post_detail", {"slug": "bilingual-post"}),
        ("main.post_detail_pt_br", {"slug": "artigo-bilingue"}),
    ]
