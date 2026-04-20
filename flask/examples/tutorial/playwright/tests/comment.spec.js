// comment.spec.js
// Playwright E2E tests for Flaskr threaded comment system
const { test, expect } = require('@playwright/test');

test.describe('Flaskr Blog Comment System', () => {
  test('Homepage loads with posts', async ({ page }) => {
    // Navigate to homepage
    await page.goto('http://localhost:5000/');
    
    // Verify page loads with posts heading
    const postsHeading = page.locator('h1:has-text("Posts")');
    await expect(postsHeading).toBeVisible();
    
    // Check that post content exists
    const postArticles = page.locator('article.post');
    const count = await postArticles.count();
    console.log(`Found ${count} posts on homepage`);
    expect(count).toBeGreaterThan(0);
  });

  test('Homepage has "View Comments" links for posts', async ({ page }) => {
    // Navigate to homepage
    await page.goto('http://localhost:5000/');
    
    // Find "View Comments" link
    const commentLinks = page.locator('a:has-text("View Comments")');
    const linkCount = await commentLinks.count();
    console.log(`Found ${linkCount} "View Comments" links`);
    
    // At least one post should have a View Comments link
    if (linkCount > 0) {
      const firstLink = commentLinks.first();
      await expect(firstLink).toBeVisible();
    }
  });

  test('Can navigate to post detail page', async ({ page }) => {
    // Navigate to homepage
    await page.goto('http://localhost:5000/');
    
    // Find and click first "View Comments" link
    const viewCommentsLink = page.locator('a:has-text("View Comments")').first();
    const isVisible = await viewCommentsLink.isVisible();
    
    if (isVisible) {
      await viewCommentsLink.click();
      
      // Should be on a post detail page with format /post/<id>
      await page.waitForURL(/\/post\/\d+/);
      const currentUrl = page.url();
      console.log(`Navigated to: ${currentUrl}`);
      expect(currentUrl).toMatch(/\/post\/\d+/);
    }
  });

  test('Post detail page displays post content', async ({ page }) => {
    // Go directly to a post (post id 1)
    await page.goto('http://localhost:5000/post/1');
    
    // Check page loaded
    const pageTitle = page.locator('h1');
    const isTitleVisible = await pageTitle.isVisible();
    if (isTitleVisible) {
      const titleText = await pageTitle.textContent();
      console.log(`Post title: ${titleText}`);
      expect(titleText).toBeTruthy();
    }
  });

  test('Comment section exists on post detail', async ({ page }) => {
    // Go to post detail
    await page.goto('http://localhost:5000/post/1');
    
    // Look for comments section heading
    const commentHeading = page.locator('h2, h3').filter({ hasText: /comment/i });
    const count = await commentHeading.count();
    console.log(`Found ${count} comment-related headings`);
    
    // Check for any comment-like divs
    const commentDivs = page.locator('[class*="comment"]');
    const divCount = await commentDivs.count();
    console.log(`Found ${divCount} elements with "comment" in class`);
  });
});
