# The midnight work log

The profile's activity section is native GitHub Markdown: tables, text and clickable links. There is no activity image, embedded live widget, AI call or external statistics renderer.

## Week and update rules

- A GitHub Action is scheduled for **00:00 Europe/Budapest every day**, including daylight-saving changes. GitHub may delay a scheduled run.
- The week starts **Monday at 00:00** and includes work through **Saturday at 23:59:59** in Budapest.
- Each midnight refresh adds the public activity available so far in that week. Tuesday's refresh includes Monday; Sunday's refresh completes Saturday.
- Sunday activity is excluded. The completed Monday–Saturday week stays visible on Sunday, until Monday's midnight reset.
- The script stores observed events in `data/activity-week.json`, so events already collected stay counted if they later fall out of GitHub's limited feed. The cache resets for the new Monday.
- Both the weekly tables and the external-contributions section update automatically. Run **Actions → Refresh public activity → Run workflow** to refresh manually.

## Data and limits

The dependency-free Python script reads only `GET /users/Nikolas-Stepan/events/public`. It requests all three available pages (at most 300 events), deduplicates event IDs, checks `public: true`, and matches the account's numeric ID across username changes. This profile repository's own activity is excluded.

The totals count push events, opened PRs, merged PRs and distinct repositories with work events. Daily rows also show reviews and comments. A push event is not a commit count. A PR merge is recognised from `action: merged`, or the older combination of `action: closed` and `merged: true`. Public branch names supply context when GitHub's compact feed omits PR titles.

The external-contributions section selects public PRs and reviews in repositories outside Nikolas-Stepan and Plumbnote. It fills itself as public contributions appear, without claiming contribution to any project in advance.

GitHub's feed can lag and exposes at most 300 recent events. Work not observed before it leaves that feed cannot be recovered by this collector. If the limit is reached within the week, the profile labels the counts as potentially partial. Client and private work are never requested or published.

## Permissions and maintenance

The workflow uses the built-in repository `GITHUB_TOKEN` with `contents: write` to commit only `README.md` and `data/activity-week.json`. No personal token or paid service is required. API errors preserve the last successful work log. Handwritten README content is kept outside the marked generated sections.

```sh
python -m unittest discover -s tests -v
python scripts/update_activity.py
python scripts/build_assets.py
```

`build_assets.py` recreates the decorative header, delivery-loop diagram and AI badges. These static design assets are separate from the native activity tables.

GitHub may disable public-repository schedules after 60 days without repository activity. Re-enable the workflow in Actions if needed; the profile displays its last successful refresh time.
