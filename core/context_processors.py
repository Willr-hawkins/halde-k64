def site(request):
    """
    The site's address, e.g. "https://halde.example". Used to build the absolute
    URLs that canonical links and social previews need. Behind Render's proxy
    the scheme comes out as https thanks to SECURE_PROXY_SSL_HEADER.
    """
    return {"site_url": f"{request.scheme}://{request.get_host()}"}