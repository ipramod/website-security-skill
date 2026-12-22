---
name: secure-wordpress
description: Add or review a WordPress plugin, theme, shortcode, admin form, AJAX action or REST route. Use for capabilities, nonces, custom post types, user input, private media and safe rendering in WordPress.
---

# WordPress plugins and themes

Suppose an author can edit an event from the dashboard. Now add an edit button on the public site. Both paths should agree on which events that author can change.

Find the hook, handler and final write. Include `admin_post_*`, `wp_ajax_*`, REST routes and any scheduled work that touches the same record. Identify which actions the site deliberately exposes to visitors.

## Check the record as well as the action

For a REST route that edits one event, register a `permission_callback` on `rest_api_init`. Validate the route parameter, look up the post and check its type. Use `current_user_can( 'edit_post', $id )` for the actual post being changed. Verify that the custom post type maps its capabilities as intended. Keep the validated route ID consistent through the write.

For an admin form, verify an action-specific nonce with `check_admin_referer`. For AJAX, use `check_ajax_referer` and check capabilities separately. A valid nonce can come from someone who lacks permission to edit this particular event. Preserve WordPress cookie authentication and nonce checks on browser REST requests.

## Keep each input in its place

- Validate allowed dates, numbers and choices. For classic form fields, account for WordPress slashing before sanitizing. Keep owner, role, price and publication state out of a general edit form unless explicitly authorized.
- Prefer the post and metadata APIs. For custom queries use `$wpdb->prepare()` with placeholders for values. Select sort columns from a fixed map.
- Escape at output with `esc_html`, `esc_attr` or `esc_url` as appropriate. Use `wp_kses_post` only where post markup is intended. Check the admin list, email and public template as separate outputs.
- Check whether a file URL works independently of the post. A private post can still refer to a public media file. Use protected delivery for restricted documents. Review page cache behavior for logged-in visitors.

## Exercise both entry points

Use a disposable local site with the relevant theme and plugins. Create two authors with one draft each. Edit the first draft as its author, then as the other author without permission. Repeat through the REST route. Confirm the second attempt leaves the title, metadata, status and scheduled jobs unchanged. Test a missing nonce separately from a missing capability.

For a review, show the proposed change and ask before editing. For a build, add these cases to the site's test suite. Use fictional data, disable outbound mail in the fixture and report any untested plugin interactions. Never change a live installation or update plugins during a review.

[REST endpoints](https://developer.wordpress.org/rest-api/extending-the-rest-api/adding-custom-endpoints/) · [WordPress nonces](https://developer.wordpress.org/apis/security/nonces/)
