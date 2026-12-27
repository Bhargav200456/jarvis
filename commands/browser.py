import webbrowser
from urllib.parse import quote_plus, urlparse

SITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "whatsapp": "https://web.whatsapp.com",
}


def open_website(address: str) -> str:
    """Open a website in the default browser. Accepts a domain or http(s) URL."""
    url = SITES.get(address.lower().strip(), address.strip())

    if "://" not in url:
        url = "https://" + url

    parts = urlparse(url)

    if parts.scheme not in ("http", "https") or "." not in parts.netloc:
        return f"{address} is not a website address."

    webbrowser.open(url)
    return f"Opening {address}."


def web_search(query: str) -> str:
    """Search Google for something and show the results in the browser."""
    webbrowser.open("https://www.google.com/search?q=" + quote_plus(query))
    return f"Searching for {query}."


def play_on_youtube(query: str) -> str:
    """Show YouTube search results for a song or video."""
    webbrowser.open(
        "https://www.youtube.com/results?search_query=" + quote_plus(query)
    )
    return f"Here is {query} on YouTube."
