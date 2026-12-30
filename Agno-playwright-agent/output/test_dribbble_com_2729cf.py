from playwright.sync_api import Page, expect


URL = "https://dribbble.com/tags/automation-website"


def test_heading_displayed(page: Page):
    page.goto(URL)

    heading = page.get_by_role(
        "heading",
        name="Automation Website",
        exact=True
    )
    expect(heading).to_be_visible()


def test_navigation_links_present(page: Page):
    page.goto(URL)

    expect(
        page.get_by_role("link", name="Explore", exact=True)
    ).to_be_visible()

    expect(
        page.get_by_role("link", name="Hire Talent", exact=True)
    ).to_be_visible()

    expect(
        page.get_by_role("link", name="Community", exact=True)
    ).to_be_visible()


def test_search_input_placeholder(page: Page):
    page.goto(URL)

    search_input = page.get_by_placeholder(
        "What are you looking for?"
    )
    expect(search_input).to_be_visible()


def test_home_logo_link(page: Page):
    page.goto(URL)

    home_link = page.locator(
        'a.site-nav__logo[aria-label="Back to home page"]'
    )

    expect(home_link).to_be_visible()


def test_signup_and_login_links(page: Page):
    page.goto(URL)

    signup_link = page.get_by_role(
        "link",
        name="Sign up",
        exact=True
    )

    login_link = page.locator(
        'a.site-nav__login[href="/session/new"]'
    )

    expect(signup_link).to_be_visible()
    expect(login_link).to_be_visible()


def test_shot_links_visible(page: Page):
    page.goto(URL)

    shot_link = page.get_by_role(
        "link",
        name="View Smart Living - Motion Experience"
    )

    expect(shot_link).to_be_visible()


def test_footer_category_links(page: Page):
    page.goto(URL)

    footer = page.get_by_role("contentinfo")

    web_design_link = footer.locator(
        'a[href="/shots/popular/web-design"]'
    ).first

    animation_link = footer.locator(
        'a[href="/shots/popular/animation"]'
    ).first

    mobile_link = footer.locator(
        'a[href="/shots/popular/mobile"]'
    ).first

    expect(web_design_link).to_be_visible()
    expect(animation_link).to_be_visible()
    expect(mobile_link).to_be_visible()
