import json

from django.utils.safestring import mark_safe

HOME_DESCRIPTION = (
    "The Halde K64: a single-dose 64 mm flat-burr espresso grinder. "
    "A fictional product launch by Will Hawkins."
)

# Same escaping as Django's json_script, so text from the database can never close the <script>
JSON_ESCAPES = {ord("<"): "\\u003C", ord(">"): "\\u003E", ord("&"): "\\u0026"}


def structured_data(data):
    """A <script type="application/ld+json"> block for search engines."""
    text = json.dumps(data, ensure_ascii=False).translate(JSON_ESCAPES)
    return mark_safe(f'<script type="application/ld+json">{text}</script>')


def home_structured_data(request, product):
    """
    Describes the launch page as an ItemPage about the grinder. Deliberately not
    a schema.org Product: the K64 is fictional, so there's no price or stock to claim.
    """
    data = {
        "@context": "https://schema.org",
        "@type": "ItemPage",
        "name": "Halde K64",
        "description": HOME_DESCRIPTION,
        "url": request.build_absolute_uri("/"),
        "inLanguage": "en-GB",
        "creator": {"@type": "Person", "name": "Will Hawkins", "url": "https://willhawkins.studio"},
    }
    if product:
        data["about"] = {"@type": "Thing", "name": product.name, "description": product.tagline}
    return structured_data(data)