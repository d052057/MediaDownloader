from urllib.parse import urlparse


def parse_source_url(raw_url):
    url = raw_url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    parsed = urlparse(url)
    domain = parsed.netloc.lower().replace("www.", "")

    if not domain:
        raise ValueError("Invalid URL provided. Please include a valid domain.")

    if "youtube.com" in domain or "youtu.be" in domain:
        site_name = "YouTube"
    elif "vimeo.com" in domain:
        site_name = "Vimeo"
    elif "twitch.tv" in domain:
        site_name = "Twitch"
    elif "tiktok.com" in domain:
        site_name = "TikTok"
    else:
        site_name = domain.split(".")[0].capitalize()

    return {
        "clean_url": url,
        "domain": domain,
        "site_name": site_name,
        "is_youtube": site_name == "YouTube",
    }
