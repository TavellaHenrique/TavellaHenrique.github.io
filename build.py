"""Build the static website with Frozen-Flask."""

from pathlib import Path

from flask_frozen import Freezer

from app import create_app
from app.services.content_loader import ContentLoader
from app.services.content_validator import ContentValidationError, ContentValidator
from app.services.post_url_generator import iter_post_detail_urls

app = create_app()

# Resolve the project root directory.
PROJECT_ROOT = Path(__file__).resolve().parent
CONTENT_ROOT = PROJECT_ROOT / "content"
content_loader = ContentLoader(CONTENT_ROOT)

# Configure the static website output directory.
app.config["FREEZER_DESTINATION"] = str(PROJECT_ROOT / "docs")
app.config["FREEZER_RELATIVE_URLS"] = True

# Initialize the static site generator.
freezer = Freezer(app)


@freezer.register_generator
def post_detail_urls():
    """Generate static URLs for localized posts that have non-empty content."""
    yield from iter_post_detail_urls(content_loader)


if __name__ == "__main__":
    # Validate content before generating public pages.
    validation_errors = ContentValidator(CONTENT_ROOT).validate_all()
    if validation_errors:
        raise ContentValidationError(validation_errors)

    # Generate the static website only when content is valid.
    freezer.freeze()
