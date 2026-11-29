"""Generate localized static URLs for published blog posts."""

from collections.abc import Iterator
from typing import Any

# Map content language codes to Flask route endpoints.
POST_DETAIL_ENDPOINTS = {
    "en": "main.post_detail",
    "pt-br": "main.post_detail_pt_br",
}


def iter_post_detail_urls(content_loader: Any) -> Iterator[tuple[str, dict[str, str]]]:
    """Yield detail-page endpoints and parameters for published, non-empty posts."""
    for post in content_loader.load_posts(include_drafts=False):
        localized_slugs = post.get("slug", {})

        for language, endpoint in POST_DETAIL_ENDPOINTS.items():
            slug = localized_slugs.get(language)
            if not slug or not content_loader.has_post_content(post, language):
                continue

            yield endpoint, {"slug": slug}
