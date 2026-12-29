# Manual test cases: Automation Website designs, themes, templates and downloadable graphic elements on Dribbble

URL: https://dribbble.com/tags/automation-website



## TC-001: Verify Main Heading Display

**Priority:** High | **Type:** UI

**Preconditions:** User is on the Automation Website tags page.

**Test data:** None

**Steps:**

1. Locate the h1 heading on the page.

**Expected result:** The h1 heading displays the text 'Automation Website'.



## TC-002: Verify Subheading Design Count

**Priority:** Medium | **Type:** UI

**Preconditions:** User is on the Automation Website tags page.

**Test data:** None

**Steps:**

1. Locate the h2 subheading text on the page.

**Expected result:** The h2 heading correctly states '126 inspirational designs, illustrations, and graphic elements from the world’s best designers. Want'.



## TC-003: Navigation to Home Page via Logo

**Priority:** High | **Type:** Navigation

**Preconditions:** User is on the Automation Website tags page.

**Test data:** None

**Steps:**

1. Click on the link with aria_label 'Back to home page'.

**Expected result:** VERIFY: User is navigated to the Dribbble home page ('/').



## TC-004: Navigation to Explore Page

**Priority:** Medium | **Type:** Navigation

**Preconditions:** User is on the Automation Website tags page.

**Test data:** None

**Steps:**

1. Click on the 'Explore' link in the navigation menu.

**Expected result:** VERIFY: User is navigated to '/shots/popular'.



## TC-005: Navigation to Sign Up Page

**Priority:** High | **Type:** Navigation

**Preconditions:** User is on the Automation Website tags page.

**Test data:** None

**Steps:**

1. Click on the 'Sign up' link.

**Expected result:** VERIFY: User is navigated to '/signups/new'.



## TC-006: Navigation to Log In Page

**Priority:** High | **Type:** Navigation

**Preconditions:** User is on the Automation Website tags page.

**Test data:** None

**Steps:**

1. Click on the 'Log in' link.

**Expected result:** VERIFY: User is navigated to '/session/new'.



## TC-007: Verify Search Input Placeholder

**Priority:** Medium | **Type:** UI

**Preconditions:** User is on the Automation Website tags page.

**Test data:** None

**Steps:**

1. Locate the search input field with ID 'autocomplete-0-input'.

**Expected result:** The search input field displays the placeholder 'What are you looking for?'.



## TC-008: Verify Search Execution

**Priority:** High | **Type:** Functional

**Preconditions:** User is on the Automation Website tags page.

**Test data:** Automation Website

**Steps:**

1. Type a search query into the search input field.

2. Click the search button with aria_label 'Search'.

**Expected result:** VERIFY: Search results matching the query are displayed or user is routed to the search results page.



## TC-009: Verify Shot Interaction Links

**Priority:** Medium | **Type:** Functional

**Preconditions:** User is on the Automation Website tags page.

**Test data:** None

**Steps:**

1. Click on any design shot link, such as 'View Smart Living - Motion Experience'.

**Expected result:** VERIFY: User is taken to the specific shot details page ('/shots/27257670-Smart-Living-Motion-Experience').



## TC-010: Verify Pro Badge Accessibility Attributes

**Priority:** Low | **Type:** Accessibility

**Preconditions:** User is on the Automation Website tags page.

**Test data:** None

**Steps:**

1. Inspect the PRO and PRO+ badge links in the DOM.

**Expected result:** All PRO/PRO+ badge links properly include the aria_label 'Pro user'.



## TC-011: Verify Like and Save Action Buttons

**Priority:** Medium | **Type:** Functional

**Preconditions:** User is viewing the design grid.

**Test data:** None

**Steps:**

1. Locate the 'Save shot' and 'Like shot' buttons for any design element.

2. Click on a 'Like shot' button.

**Expected result:** VERIFY: The button registers the interaction or prompts the user to log in.



## TC-012: Verify Footer/Category Tag Links

**Priority:** Low | **Type:** Navigation

**Preconditions:** User scrolls to the bottom of the Automation Website tags page.

**Test data:** None

**Steps:**

1. Click on the 'Web Design' link.

**Expected result:** VERIFY: User is navigated to '/shots/popular/web-design'.

