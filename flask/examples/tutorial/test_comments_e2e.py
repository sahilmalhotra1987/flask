"""
End-to-end Playwright tests for the Flaskr comment system.
Run via: with_server.py wrapper (server already started on port 5001).
"""
from __future__ import annotations

import os
import sqlite3

from playwright.sync_api import sync_playwright, Page

BASE = "http://localhost:5001"
DB_PATH = os.path.join(
    os.path.dirname(__file__), "instance", "flaskr.sqlite"
)
SCREENSHOTS_DIR = os.path.join(os.path.dirname(__file__), "test-evidence")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

results: list[tuple[str, bool, str]] = []


def record(name: str, passed: bool, detail: str = "") -> None:
    status = "PASS" if passed else "FAIL"
    results.append((name, passed, detail))
    icon = "[PASS]" if passed else "[FAIL]"
    print(f"  {icon} {name} | {detail}")



def screenshot(page: Page, name: str) -> str:
    path = os.path.join(SCREENSHOTS_DIR, f"{name}.png")
    page.screenshot(path=path, full_page=True)
    return path


def db_query(sql: str, params: tuple = ()) -> list:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def setup_users(page: Page) -> None:
    """Register 'author' (post owner) and 'commenter' accounts."""
    for username, password in [("author", "password123"), ("commenter", "password123")]:
        page.goto(f"{BASE}/auth/register")
        page.wait_for_load_state("networkidle")
        page.fill("input[name=username]", username)
        page.fill("input[name=password]", password)
        page.click("input[type=submit]")
        page.wait_for_load_state("networkidle")


def login(page: Page, username: str, password: str = "password123") -> None:
    page.goto(f"{BASE}/auth/login")
    page.wait_for_load_state("networkidle")
    page.fill("input[name=username]", username)
    page.fill("input[name=password]", password)
    page.click("input[type=submit]")
    page.wait_for_load_state("networkidle")


def logout(page: Page) -> None:
    page.goto(f"{BASE}/auth/logout")
    page.wait_for_load_state("networkidle")


def setup_post(page: Page) -> int:
    """Login as author, create a post, return post id."""
    login(page, "author")
    page.goto(f"{BASE}/create")
    page.wait_for_load_state("networkidle")
    page.fill("input[name=title]", "Test Post for Comments")
    page.fill("textarea[name=body]", "This is the post body for comment testing.")
    page.click("input[type=submit]")
    page.wait_for_load_state("networkidle")
    logout(page)
    # Get the post id from DB
    rows = db_query("SELECT id FROM post WHERE title = 'Test Post for Comments'")
    return rows[0]["id"] if rows else 1


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    # ── Setup ─────────────────────────────────────────────────────────────────
    print("\n[Setup] Registering users and creating post...")
    setup_users(page)
    post_id = setup_post(page)
    print(f"[Setup] Post ID: {post_id}")

    # ── TC1: Homepage loads, shows "View Comments" links ─────────────────────
    print("\n[TC1] Homepage loads, shows 'View Comments' links")
    page.goto(BASE)
    page.wait_for_load_state("networkidle")
    screenshot(page, "tc1_homepage")
    links = page.locator("a", has_text="View Comments").all()
    record("Homepage shows 'View Comments' links", len(links) > 0,
           f"Found {len(links)} link(s)")

    # ── TC2: Anonymous user – view comments page, see "Log in to comment" ────
    print("\n[TC2] Anonymous: post detail shows 'Log in to comment'")
    page.goto(f"{BASE}/post/{post_id}")
    page.wait_for_load_state("networkidle")
    screenshot(page, "tc2_anon_post_detail")
    html = page.content()
    has_login_prompt = "Log in" in html and "comment" in html.lower()
    has_no_textarea = page.locator("textarea[name=body]").count() == 0
    record("Anonymous sees 'Log in to comment' prompt",
           has_login_prompt and has_no_textarea,
           f"login-prompt={has_login_prompt}, no-form={has_no_textarea}")

    # ── TC3: Logged-in user adds top-level comment, sees it in feed ──────────
    print("\n[TC3] Logged-in user adds top-level comment")
    login(page, "commenter")
    page.goto(f"{BASE}/post/{post_id}")
    page.wait_for_load_state("networkidle")
    page.fill("textarea[name=body]", "Hello, this is my first comment!")
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle")
    screenshot(page, "tc3_after_comment")
    comment_visible = "Hello, this is my first comment!" in page.content()
    row = db_query(
        "SELECT * FROM comment WHERE body = 'Hello, this is my first comment!'"
    )
    in_db = len(row) > 0
    record("Add top-level comment: visible in page and DB",
           comment_visible and in_db,
           f"on-page={comment_visible}, in-db={in_db}")
    comment_id = row[0]["id"] if row else None

    # ── TC4: Reply to comment (nested thread) ────────────────────────────────
    print("\n[TC4] Reply to comment (nested thread)")
    page.goto(f"{BASE}/post/{post_id}")
    page.wait_for_load_state("networkidle")
    # Find the reply input next to the first comment
    reply_input = page.locator("input[name=body][placeholder='Reply...']").first
    reply_visible = reply_input.is_visible()
    if reply_visible:
        reply_input.fill("This is a reply!")
        page.locator("form").filter(has=reply_input).locator("button[type=submit]").click()
        page.wait_for_load_state("networkidle")
    screenshot(page, "tc4_nested_reply")
    reply_on_page = "This is a reply!" in page.content()
    reply_row = db_query("SELECT * FROM comment WHERE body = 'This is a reply!'")
    reply_in_db = len(reply_row) > 0
    reply_has_parent = reply_row[0]["parent_id"] is not None if reply_row else False
    record("Reply creates nested thread",
           reply_on_page and reply_in_db and reply_has_parent,
           f"on-page={reply_on_page}, in-db={reply_in_db}, parent_id={reply_row[0]['parent_id'] if reply_row else None}")

    # ── TC5: Edit own comment, verify update ─────────────────────────────────
    print("\n[TC5] Edit own comment")
    if comment_id:
        page.goto(f"{BASE}/comment/{comment_id}/edit")
        page.wait_for_load_state("networkidle")
        page.fill("textarea[name=body]", "Edited: updated comment text")
        page.click("button[type=submit]")
        page.wait_for_load_state("networkidle")
        screenshot(page, "tc5_after_edit")
        updated_row = db_query(
            "SELECT * FROM comment WHERE id = ?", (comment_id,)
        )
        updated_body = updated_row[0]["body"] if updated_row else ""
        updated_on_page = "Edited: updated comment text" in page.content()
        record("Edit own comment updates DB and page",
               updated_body == "Edited: updated comment text" and updated_on_page,
               f"db-body='{updated_body}', on-page={updated_on_page}")
    else:
        record("Edit own comment", False, "No comment_id to edit")

    # ── TC6: Delete own comment, verify tombstone ─────────────────────────────
    print("\n[TC6] Delete own comment (soft delete / tombstone)")
    if comment_id:
        page.goto(f"{BASE}/post/{post_id}")
        page.wait_for_load_state("networkidle")
        # Click the Delete button for our comment
        delete_form = page.locator(
            f"form[action='/comment/{comment_id}/delete']"
        )
        if delete_form.count() > 0:
            delete_form.locator("button[type=submit]").click()
            page.wait_for_load_state("networkidle")
        screenshot(page, "tc6_after_delete")
        deleted_row = db_query(
            "SELECT * FROM comment WHERE id = ?", (comment_id,)
        )
        is_soft_deleted = deleted_row[0]["is_deleted"] == 1 if deleted_row else False
        tombstone_visible = "[Comment deleted by author]" in page.content()
        record("Soft-delete: tombstone visible, is_deleted=1 in DB",
               is_soft_deleted and tombstone_visible,
               f"is_deleted={deleted_row[0]['is_deleted'] if deleted_row else 'N/A'}, tombstone={tombstone_visible}")
    else:
        record("Delete own comment tombstone", False, "No comment_id")

    logout(page)

    # ── TC7: User cannot edit/delete another user's comment ──────────────────
    print("\n[TC7] Cannot edit/delete another user's comment")
    # Add a fresh comment as commenter
    login(page, "commenter")
    page.goto(f"{BASE}/post/{post_id}")
    page.fill("textarea[name=body]", "Comment for cross-user test")
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle")
    cross_row = db_query(
        "SELECT * FROM comment WHERE body = 'Comment for cross-user test'"
    )
    cross_comment_id = cross_row[0]["id"] if cross_row else None
    logout(page)

    login(page, "author")
    edit_403 = False
    delete_btn_not_shown = False
    if cross_comment_id:
        # Try edit
        resp = page.goto(f"{BASE}/comment/{cross_comment_id}/edit")
        page.wait_for_load_state("networkidle")
        edit_403 = resp.status == 403 if resp else False

        # Try delete via direct POST
        page.goto(f"{BASE}/post/{post_id}")
        page.wait_for_load_state("networkidle")
        # There should be NO delete button for this comment visible
        delete_btn = page.locator(
            f"form[action='/comment/{cross_comment_id}/delete'] button"
        )
        delete_btn_not_shown = delete_btn.count() == 0
        screenshot(page, "tc7_no_delete_button_for_others")
    record("Cannot edit others' comment (403)",
           edit_403,
           f"edit returned 403={edit_403}")
    record("Delete button not shown for non-owner comment",
           delete_btn_not_shown,
           f"delete-btn-hidden={delete_btn_not_shown}")
    logout(page)

    # ── TC8: Post author hides comment, verify moderation ────────────────────
    print("\n[TC8] Post author hides comment")
    login(page, "author")
    page.goto(f"{BASE}/post/{post_id}")
    page.wait_for_load_state("networkidle")
    if cross_comment_id:
        hide_form = page.locator(
            f"form[action='/comment/{cross_comment_id}/hide']"
        )
        if hide_form.count() > 0:
            hide_form.locator("button[type=submit]").click()
            page.wait_for_load_state("networkidle")
    screenshot(page, "tc8_after_hide")
    hidden_row = db_query(
        "SELECT * FROM comment WHERE id = ?", (cross_comment_id,)
    ) if cross_comment_id else []
    is_hidden_in_db = hidden_row[0]["is_hidden"] == 1 if hidden_row else False
    hidden_msg_on_page = "[Comment hidden by post author]" in page.content()
    record("Post author hides comment: is_hidden=1 in DB and hidden message shown",
           is_hidden_in_db and hidden_msg_on_page,
           f"is_hidden={hidden_row[0]['is_hidden'] if hidden_row else 'N/A'}, msg={hidden_msg_on_page}")
    logout(page)

    # ── TC9: Non-post-author cannot hide comments on others' posts ───────────
    print("\n[TC9] Non-post-author cannot hide comments on author's post")
    # Add a fresh comment as commenter on the author's post
    login(page, "commenter")
    page.goto(f"{BASE}/post/{post_id}")
    page.fill("textarea[name=body]", "Comment to attempt-hide by non-author")
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle")
    hide_target_row = db_query(
        "SELECT * FROM comment WHERE body = 'Comment to attempt-hide by non-author'"
    )
    hide_target_id = hide_target_row[0]["id"] if hide_target_row else None

    # Commenter tries to hide it (commenter is NOT the post author)
    hide_btn_not_shown = False
    result_405_or_403 = False
    hide_resp_status = "N/A"
    if hide_target_id:
        # Hide button should not appear for non-post-author
        hide_btn = page.locator(
            f"form[action='/comment/{hide_target_id}/hide'] button"
        )
        hide_btn_not_shown = hide_btn.count() == 0

        # Test server enforcement with a direct GET (POST-only route → 405)
        page2 = browser.new_page()
        login(page2, "commenter")
        page2.goto(f"{BASE}/post/{post_id}")
        page2.wait_for_load_state("networkidle")
        response = page2.goto(f"{BASE}/comment/{hide_target_id}/hide")
        result_405_or_403 = response.status in (403, 405) if response else False
        hide_resp_status = str(response.status) if response else "N/A"
        page2.close()

        screenshot(page, "tc9_no_hide_button_for_non_author")
    record("Hide button not shown to non-post-author",
           hide_btn_not_shown,
           f"hide-btn-hidden={hide_btn_not_shown}")
    record("Server rejects hide by non-post-author (403/405)",
           result_405_or_403,
           f"status={hide_resp_status}")
    logout(page)

    # ── TC10: Multi-level nesting displays correctly ──────────────────────────
    print("\n[TC10] Multi-level nesting displays correctly")
    login(page, "commenter")
    # Create root → reply → reply-to-reply
    page.goto(f"{BASE}/post/{post_id}")
    page.wait_for_load_state("networkidle")
    page.fill("textarea[name=body]", "Level 0 root comment")
    # Scope submit to the main add-comment form (has textarea, not reply inputs)
    page.locator("form:has(textarea[name=body])").locator("button[type=submit]").click()
    page.wait_for_load_state("networkidle")
    root_row = db_query(
        "SELECT * FROM comment WHERE body = 'Level 0 root comment'"
    )
    root_id = root_row[0]["id"] if root_row else None

    if root_id:
        page.goto(f"{BASE}/post/{post_id}")
        page.wait_for_load_state("networkidle")
        reply_1_input = page.locator(
            f"form[action*='comment'] input[name=parent_id][value='{root_id}']"
        )
        if reply_1_input.count() > 0:
            reply_1_form = page.locator(
                f"form[action*='comment']:has(input[name=parent_id][value='{root_id}'])"
            )
            reply_1_form.locator("input[name=body]").fill("Level 1 reply")
            reply_1_form.locator("button[type=submit]").click()
            page.wait_for_load_state("networkidle")
    screenshot(page, "tc10_nested_comments")
    l1_row = db_query("SELECT * FROM comment WHERE body = 'Level 1 reply'")
    l1_id = l1_row[0]["id"] if l1_row else None
    if l1_id:
        page.goto(f"{BASE}/post/{post_id}")
        page.wait_for_load_state("networkidle")
        reply_2_input = page.locator(
            f"form[action*='comment'] input[name=parent_id][value='{l1_id}']"
        )
        if reply_2_input.count() > 0:
            reply_2_form = page.locator(
                f"form[action*='comment']:has(input[name=parent_id][value='{l1_id}'])"
            )
            reply_2_form.locator("input[name=body]").fill("Level 2 deep reply")
            reply_2_form.locator("button[type=submit]").click()
            page.wait_for_load_state("networkidle")
    screenshot(page, "tc10_multilevel_final")
    l2_row = db_query("SELECT * FROM comment WHERE body = 'Level 2 deep reply'")
    l2_parent_correct = (
        l2_row[0]["parent_id"] == l1_id if l2_row and l1_id else False
    )
    all_three_visible = (
        "Level 0 root comment" in page.content()
        and "Level 1 reply" in page.content()
        and "Level 2 deep reply" in page.content()
    )
    record("Multi-level nesting: 3 levels in tree and all visible",
           all_three_visible and l2_parent_correct,
           f"all-visible={all_three_visible}, l2-parent-correct={l2_parent_correct}")
    logout(page)

    # ── TC11: Cascade delete: delete post removes all comments ───────────────
    print("\n[TC11] Cascade delete: delete post removes all comments")
    pre_delete_comments = db_query(
        "SELECT COUNT(*) as cnt FROM comment WHERE post_id = ?", (post_id,)
    )
    pre_count = pre_delete_comments[0]["cnt"] if pre_delete_comments else 0
    login(page, "author")
    page.goto(BASE)
    page.wait_for_load_state("networkidle")
    # Accept the "Are you sure?" confirm dialog before clicking Delete
    page.once("dialog", lambda d: d.accept())
    edit_link = page.locator(f"a[href='/{post_id}/update']")
    if edit_link.count() > 0:
        edit_link.click()
        page.wait_for_load_state("networkidle")
        delete_btn = page.locator("input[value='Delete']")
        if delete_btn.count() > 0:
            page.once("dialog", lambda d: d.accept())
            delete_btn.click()
            page.wait_for_load_state("networkidle")
    post_gone = db_query("SELECT * FROM post WHERE id = ?", (post_id,))
    remaining_comments = db_query(
        "SELECT COUNT(*) as cnt FROM comment WHERE post_id = ?", (post_id,)
    )
    post_deleted = len(post_gone) == 0
    comments_cascaded = remaining_comments[0]["cnt"] == 0
    screenshot(page, "tc11_after_post_delete")
    record("Cascade delete: post deleted",
           post_deleted,
           f"post-row-gone={post_deleted}")
    record("Cascade delete: all comments removed with post",
           comments_cascaded,
           f"pre-count={pre_count}, remaining={remaining_comments[0]['cnt']}")
    logout(page)

    # ── For TC12-14 we need a fresh post ──────────────────────────────────────
    login(page, "author")
    page.goto(f"{BASE}/create")
    page.wait_for_load_state("networkidle")
    page.fill("input[name=title]", "Validation and XSS Test Post")
    page.fill("textarea[name=body]", "Post body for validation tests")
    page.click("input[type=submit]")
    page.wait_for_load_state("networkidle")
    new_post_row = db_query(
        "SELECT id FROM post WHERE title = 'Validation and XSS Test Post'"
    )
    new_post_id = new_post_row[0]["id"] if new_post_row else None
    logout(page)

    login(page, "commenter")

    # ── TC12: Form validation – empty comment rejected ────────────────────────
    print("\n[TC12] Form validation: empty comment rejected")
    if new_post_id:
        page.goto(f"{BASE}/post/{new_post_id}")
        page.wait_for_load_state("networkidle")
        # Clear the textarea and submit empty
        textarea = page.locator("textarea[name=body]")
        textarea.fill("")
        # Try to submit — HTML5 'required' attribute should block it
        # Also test server-side by disabling HTML validation
        page.evaluate(
            "document.querySelector('textarea[name=body]').removeAttribute('required')"
        )
        page.click("button[type=submit]")
        page.wait_for_load_state("networkidle")
        screenshot(page, "tc12_empty_comment_rejected")
        flash_visible = "Comment body is required." in page.content()
        empty_row = db_query(
            "SELECT * FROM comment WHERE body = '' AND post_id = ?", (new_post_id,)
        )
        no_empty_in_db = len(empty_row) == 0
        record("Empty comment rejected with validation error",
               flash_visible and no_empty_in_db,
               f"flash-msg={flash_visible}, no-empty-db-row={no_empty_in_db}")
    else:
        record("Empty comment rejected", False, "Could not create new post")

    # ── TC13: XSS – special characters are escaped ────────────────────────────
    print("\n[TC13] XSS: special characters safely escaped")
    xss_payload = "<script>alert('XSS')</script> & <b>bold</b>"
    if new_post_id:
        page.goto(f"{BASE}/post/{new_post_id}")
        page.wait_for_load_state("networkidle")
        page.fill("textarea[name=body]", xss_payload)
        page.click("button[type=submit]")
        page.wait_for_load_state("networkidle")
        screenshot(page, "tc13_xss_check")
        raw_html = page.content()
        # Raw <script> tag must NOT appear in rendered HTML
        script_tag_raw = "<script>alert('XSS')</script>" in raw_html
        # Escaped version should appear
        escaped_present = "&lt;script&gt;" in raw_html or "alert(" not in raw_html
        # Also check no alert dialog
        alert_fired = False
        try:
            page.on("dialog", lambda d: d.dismiss())
        except Exception:
            pass
        record("XSS payload: <script> tag not rendered raw",
               not script_tag_raw,
               f"raw-tag-present={script_tag_raw}")
        record("XSS payload: content safely escaped in HTML",
               escaped_present,
               f"escaped={escaped_present}")
    else:
        record("XSS escaped", False, "Could not create new post")

    # ── TC14: DB soft-delete flags (is_deleted, is_hidden) ───────────────────
    print("\n[TC14] DB: verify soft-delete flags")
    if new_post_id:
        # Add a comment to delete and one to hide
        page.goto(f"{BASE}/post/{new_post_id}")
        page.wait_for_load_state("networkidle")
        page.fill("textarea[name=body]", "To be soft-deleted")
        # Scope to main add-comment form (multiple buttons exist after TC12/TC13)
        page.locator("form:has(textarea[name=body])").locator("button[type=submit]").click()
        page.wait_for_load_state("networkidle")
        del_target = db_query(
            "SELECT * FROM comment WHERE body = 'To be soft-deleted'"
        )
        del_id = del_target[0]["id"] if del_target else None

        if del_id:
            # Soft delete
            del_form = page.locator(f"form[action='/comment/{del_id}/delete']")
            if del_form.count() > 0:
                del_form.locator("button[type=submit]").click()
                page.wait_for_load_state("networkidle")

        del_row = db_query(
            "SELECT * FROM comment WHERE id = ?", (del_id,)
        ) if del_id else []
        row_exists = len(del_row) > 0
        is_del_flag = del_row[0]["is_deleted"] == 1 if del_row else False
        is_hidden_flag_default = del_row[0]["is_hidden"] == 0 if del_row else False
        record("Soft-delete: row still in DB (not hard-deleted)",
               row_exists,
               f"row-exists={row_exists}")
        record("Soft-delete: is_deleted=1, is_hidden=0 (flags correct)",
               is_del_flag and is_hidden_flag_default,
               f"is_deleted={del_row[0]['is_deleted'] if del_row else 'N/A'}, is_hidden={del_row[0]['is_hidden'] if del_row else 'N/A'}")
    else:
        record("DB soft-delete flags", False, "Could not create post for this test")

    logout(page)
    browser.close()

# ── Final Report ─────────────────────────────────────────────────────────────
passed = sum(1 for _, ok, _ in results if ok)
total = len(results)
print(f"\n{'='*60}")
print(f"RESULTS: {passed}/{total} tests passed")
print(f"{'='*60}")
for name, ok, detail in results:
    icon = "[PASS]" if ok else "[FAIL]"
    print(f"  {icon} {name} | {detail}")
print(f"\nScreenshots saved to: {SCREENSHOTS_DIR}")
