# Recording AMP (KMP) training videos

AMP is the kingdom management platform (KMP) used by SCA kingdoms. These notes come from producing a series of AMP
Gatherings training videos. Use the [AMP Training layout](training.md#amp-training-layout) for desktop lessons and match the task, role and step order in the PDF.

## Before anything: which install, and is it training data?
Ask the user, in chat:
1. **The exact install URL** to record against, e.g. a kingdom's training tenant or a local development copy.
   Never take it from `.env`, app config, bookmarks or an earlier session.
2. **Their confirmation that it is filled with training data only**: the fictional seed or training members, no real
   members' names, SCA or legal names, emails, addresses, phone numbers, waivers or warrant records.

Restate both in the plan. If the answer is "production" or "it has real member data", don't record: suggest a training
tenant or a local copy loaded with the project's seed data. The recordings create, edit, cancel and delete records and
auto-accept confirmation dialogs, so this matters for the data as well as for privacy.

## Accounts and permissions
- Record each role with the matching test account from the training data (e.g. a local seneschal for event setup, a
  kingdom calendar deputy for publishing). Ask the user which test accounts to use; don't guess from the database.
- The user signs in with `save-login.mjs`, once per account (`state-seneschal.json`, `state-deputy.json`, …), unless the
  install is a local development host whose seed files hold the test passwords.
- Check that each test account actually has the permissions the script describes before recording; missing permissions
  show up as hidden buttons mid-take.

## On-screen details
- **Training banner:** AMP training tenants show a banner. Ask whether to hide it; if yes, hide it with CSS in the
  recorder's init script (e.g. `.kmp-training-banner{display:none!important}`) and list that in the report.
- **Debug toolbar:** development installs may show the CakePHP DebugKit toolbar; hide its iframe the same way.
- **Sticky header:** set `HEADER_SEL` to the top navbar (e.g. `header.navbar`) so `show()` doesn't hide content under it.
- **Dropdowns:** use `choose()`; native lists never appear in the screencast.
- **Locations:** the gathering location field uses Google address lookup. Use `suggest()` with
  `page.locator('.pac-container .pac-item').filter({hasText:'…'})`. Maps and lookups only work if the install has a
  Google Maps key; check before recording, and re-check after the install is rebuilt.
- **Tabs load by AJAX/Turbo frames:** after clicking a tab, wait for network idle *and* for a specific row or name in that
  tab to be visible before holding on it, or the frames show it half-loaded.
- **Date and time inputs:** fill dates directly after a visible tap; times are usually `<select>`s (`choose()`).

## Data between takes
- Chapters that create, cancel or delete gatherings change the training data. Ask the user how they reset it (a reset
  command, a SQL snapshot, or deleting the created records by hand) and reset before each re-record, so later chapters see
  the expected state.
- Note every record the recordings created or changed in the final report.

## Script wording
- Use the kingdom's own terms for offices and roles, and have the kingdom's reviewers check the scripts; expect at least one
  feedback round.
- Describe what the app does in a way that stays true: e.g. say the public event page is generated automatically from the
  gathering's details, rather than implying someone writes it.
- Spell acronyms for the voice: "A M P", "R S V P".
