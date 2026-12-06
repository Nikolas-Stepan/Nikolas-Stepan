# The public activity board

The profile refreshes every day around **07:23 Europe/Budapest**, including daylight-saving changes. GitHub may delay scheduled jobs. Run **Actions → Refresh public activity → Run workflow** to refresh it manually.

The dependency-free Python script reads only `GET /users/Nikolas-Stepan/events/public`. It requests all three available pages (at most 300 events), deduplicates event IDs, checks `public: true`, and matches the account's numeric ID so the previous username does not hide older public work. It excludes this profile repo's own activity to avoid a self-updating feedback loop.

The window covers today and the previous six calendar days in Budapest. The cards count push events, opened PRs, merged PRs and distinct repositories with work events. The chart also includes issue work, reviews, public releases and public comments. A push event is not a commit count. A PR merge is counted when GitHub reports `action: merged`, or the older combination of `action: closed` and `merged: true`. If the compact feed omits a PR title, its public branch name provides context instead.

GitHub's event feed can lag, omits private work, and is capped at 300 events within 30 days. If the returned feed reaches its cap inside the seven-day window, the board explicitly labels its counts as potentially partial. This is a public work log, not a complete contribution graph or a productivity measurement.

The workflow uses the repository's built-in `GITHUB_TOKEN` and `contents: write` to commit the board. No personal access token, AI API key, paid service or external statistics renderer is needed. It never requests private events, reads local workspaces or sends messages. It updates only the marked README section and `assets/activity.svg`; hand-written content stays separate. API errors fail the run and preserve the last successful board.

## Local maintenance

```sh
python -m unittest discover -s tests -v
python scripts/update_activity.py
python scripts/build_assets.py
```

`build_assets.py` recreates the custom header, delivery-loop diagram and AI badges. The activity script recreates its own SVG. All artwork is stored in this repository and has descriptive alternative text in the README.

GitHub can disable public-repository schedules after 60 days without repository activity. To resume, re-enable the workflow in Actions. Check the last-updated date on the profile if the board looks stale.
