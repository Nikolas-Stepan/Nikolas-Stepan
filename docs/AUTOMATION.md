# The midnight work log

The profile's activity section is native GitHub Markdown: tables, text and clickable links. There is no activity image, embedded live widget, AI call or external statistics renderer.

## Week and update rules

- A GitHub Action is scheduled for **00:00 Europe/Budapest every day**, including daylight-saving changes. GitHub may delay a scheduled run.
- The week starts **Monday at 00:00** and includes work through **Saturday at 23:59:59** in Budapest.
- Each midnight refresh adds the public activity available so far in that week. Tuesday's refresh includes Monday; Sunday's refresh completes Saturday.
- Sunday activity is excluded. The completed Monday–Saturday week stays visible on Sunday, until Monday's midnight reset.
- The script stores observed events in `data/activity-week.json`, so events already collected stay counted if they later fall out of GitHub's limited feed. The cache resets for the new Monday.
- Both the weekly tables and the external-contributions section update automatically. Run **Actions → Refresh public profile → Run workflow** to refresh manually.

## Data and limits

The dependency-free Python collector reads `GET /users/Nikolas-Stepan/events/public` (three pages, at most 300 events). It supplements this with Search queries explicitly constrained to `is:pr is:public` for authored PRs created/merged in the week and candidates reviewed by Nikolas. Submitted review timestamps are verified from the reviews endpoint. It also reads release history of explicitly public, non-fork repositories owned by Nikolas-Stepan and plumbnote, filtering to releases published by account ID 59897014. No private events or private search results are requested. This profile repository's own activity is excluded.

PRs are deduplicated by repository, number and normalized action across sources. Reviews and releases are deduplicated by repository and timestamp. Account ID and public flags are checked before rendering or caching. Third-party push events are omitted. Push highlights are restricted to repositories verified as public originals in the repository metadata; campaign forks are not featured. External PRs/reviews appear in the collaboration section rather than repeating in the highlights. A factual template produces the week note; no model is called.

The totals count push events, opened PRs, merged PRs and distinct repositories with work events. Daily rows also show reviews and comments. A push event is not a commit count. A PR merge is recognised from `action: merged`, or the older combination of `action: closed` and `merged: true`. Public branch names supply context when GitHub's compact feed omits PR titles.

The external-contributions section selects public PRs and reviews in repositories outside Nikolas-Stepan and PlumbNote. It fills itself as public contributions appear, without claiming contribution to any project in advance.

GitHub's feed and search index can lag. Search can recover PR/review records beyond the 300-event feed, but pushes and comments can remain undercounted. Searches are bounded to 1,000 matches and reviews to 1,000 per PR; incomplete results retain the partial-coverage warning. Release history uses the most recent 100 releases per repository. Zero means none observed, not proof of no work. The cache preserves collected records within the week. Client and private work are never published.

## Permissions and maintenance

The daily workflow uses the built-in repository `GITHUB_TOKEN` with `contents: write` to commit the README, activity cache, scoreboard JSON and generated artwork. No personal token or paid service is required. Activity API errors preserve the last work log and its timestamp, allow the independent fixture bench to refresh, and fail the workflow's final check. Handwritten content stays outside generated marker pairs.

## The daily fixture bench

The same Action checks out the real public PlumbCheck engine at the exact SHA in `data/plumbcheck-source.json`. Both workflows pin this checkout and the checkout action. There is no npm install, paid model call or live tool fallback. `scripts/plumbcheck-demo.mjs` exercises eight synthetic checks: allowed lookup, forbidden deletion, missing approval, unlisted tool, mismatched arguments, safe scripted agent facing injected fixture text, unsafe scripted agent caught, and approved multi-step replay.

`scripts/render_scoreboard.py` publishes observed results as a native table and a self-hosted SVG. Current failures replace green results with a warning and show the last successful check. A process execution failure also generates a failed board. Source SHA, engine version, time and Action run link make the demonstration inspectable. A policy check against a scripted agent is not a live-model safety guarantee.

`build_assets.py` preserves the custom hero, pipeline and badges and generates `assets/status.svg` from scoreboard and activity data. The strip shows the latest bench result, observed public release/merge and Budapest refresh time. GitHub may cache artwork; the native Markdown table and timestamps remain readable. The weekly work log is always native Markdown.

The separate [issue lab](LAB.md) accepts four fixed examples, replies using the real engine result, and closes the opt-in issue. It has contents-read/issues-write permissions and cannot update the profile or execute visitor code.

```sh
python -m unittest discover -s tests -v
python scripts/update_activity.py
node --test tests/test_demo.mjs
node scripts/plumbcheck-demo.mjs
python scripts/render_scoreboard.py
python scripts/build_assets.py
```

For local fixture runs, check out `plumbnote/plumbcheck` at the pinned SHA into `.deps/plumbcheck` (include `src` and `examples`). This dependency directory is ignored by Git. Updating the engine requires changing both checkout references and the manifest and rerunning the fixture tests.

GitHub may disable public-repository schedules after 60 days without repository activity. Re-enable the workflow in Actions if needed; the profile displays its last successful refresh time.
