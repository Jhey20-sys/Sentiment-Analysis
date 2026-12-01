# Ethical data collection checklist

From the Week 14 brief. Each member checks this before and after collecting.

1. **Public comments only**
   - [ ] Source is a public page, public post, public news outlet or public community page
   - [ ] Nothing from private groups or private individuals
2. **No names or personal identifiers**
   - [ ] Stored only: comment text, timestamp, reaction (optional), and a source id for the post
   - [ ] No usernames, profile photos, links to personal accounts or personal information
   - [ ] Tagged names typed inside comments were removed
3. **No engagement**
   - [ ] Did not reply, react or post
4. **Sensitive topics (politics, disaster, mental health)**
   - [ ] Skipped personal stories and distressing or identifying details
5. **Allowed methods**
   - [ ] Manual copying to CSV
   - [ ] Nothing bypassed security or privacy restrictions

What the code does: rejects files with extra columns; replaces @mentions, emails, Philippine mobile
numbers and social-media links; lists possible names for review. **It cannot recognize every
name or personal story, so a person must check.**

Links in `sources.csv` must point to public posts or videos, not personal accounts.
