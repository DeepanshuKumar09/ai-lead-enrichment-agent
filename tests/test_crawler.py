
from app.scraper.crawler import WebsiteCrawler


def test_normalize_domain():
    crawler = WebsiteCrawler()

    assert crawler.normalize_domain("postman.com") == "https://postman.com"
    assert crawler.normalize_domain("https://postman.com") == "https://postman.com"


def test_same_domain():
    crawler = WebsiteCrawler()

    assert crawler.is_same_domain(
        "https://postman.com/about",
        "https://postman.com"
    )

    assert crawler.is_same_domain(
        "https://www.postman.com/about",
        "https://postman.com"
    )

    assert not crawler.is_same_domain(
        "https://example.com",
        "https://postman.com"
    )


def test_discover_relevant_links():
    crawler = WebsiteCrawler()

    html = """
    <html>
        <body>
            <a href="/about">About Us</a>
            <a href="/team">Our Team</a>
            <a href="/contact">Contact</a>
            <a href="/pricing">Pricing</a>
            <a href="/blog">Blog</a>
            <a href="https://external.com">External</a>
            <a href="mailto:hello@example.com">Email</a>
            <a href="/document.pdf">PDF</a>
        </body>
    </html>
    """

    links = crawler.discover_links(html, "https://postman.com")

    assert "https://postman.com/about" in links
    assert "https://postman.com/team" in links
    assert "https://postman.com/contact" in links
    assert "https://postman.com/pricing" in links

    assert "https://external.com" not in links
    assert not any("mailto:" in link for link in links)
    assert not any(".pdf" in link for link in links)


def test_relevant_links_are_prioritized():
    crawler = WebsiteCrawler()

    links = [
        "https://postman.com/blog",
        "https://postman.com/about",
        "https://postman.com/team",
        "https://postman.com/contact",
    ]

    ranked_links = crawler.rank_links(links)

    assert ranked_links.index(
        "https://postman.com/about"
    ) < ranked_links.index(
        "https://postman.com/blog"
    )

    assert ranked_links.index(
        "https://postman.com/team"
    ) < ranked_links.index(
        "https://postman.com/blog"
    )

    assert ranked_links.index(
        "https://postman.com/contact"
    ) < ranked_links.index(
        "https://postman.com/blog"
    )
