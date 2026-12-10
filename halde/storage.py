from whitenoise.storage import CompressedManifestStaticFilesStorage


class StaticStorage(CompressedManifestStaticFilesStorage):
    """
    WhiteNoise's compressed, fingerprinted static files, plus fingerprinting
    for the imports inside our JavaScript modules.

    Without this, a page loads hero-boot.3f2a1c.js (cached for a year), but
    its `import "./motion.js"` asks for the plain name, which can only be
    cached for a minute. With it, those imports point at motion.8b0d4e.js too.
    Bare imports like "three" are left alone: the import map resolves those.
    """

    support_js_module_import_aggregation = True