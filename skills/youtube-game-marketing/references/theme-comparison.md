# Optional devlog theme advice

The developer can choose, veto or replace any theme. If they want evidence, use the local helper with a private, owner-prepared CSV. It prints plain text without connecting to Studio. Python 3.9+ is enough.

## Start with a real game moment

Run from the skill folder. Without data, the helper interviews the developer and suggests a test plan. Pass one or two verified, unused game details with `--detail` to get two unranked story ideas when evidence is missing or inconclusive. The following details are fictional.

```sh
python scripts/compare_themes.py --detail "The ledge moves on landing" --detail "The rope pulls the miner back"
python scripts/compare_themes.py owner.csv --theme diary --theme challenge
python scripts/compare_themes.py owner.csv --goal devlog --evidence-only
```

## Match the uploads first

Use anonymous upload IDs and [Studio Advanced Mode](https://support.google.com/youtube/answer/9717005?hl=en). Choose the same channel, game, format, traffic scope and completed lifespan, such as the [first seven days](https://support.google.com/youtube/answer/16766491?hl=en). Give each set one `match` label before checking performance. Match audience, milestone, release period and promotion. Include weak uploads. Enter 61.5% as `61.5`. Leave unavailable rates and counts blank.

| Goal | Fields | Meaning |
| --- | --- | --- |
| `devlog` (default) | Both Shorts rows below | First compare how often viewers stayed, then how much they watched on those **same uploads**. |
| `hook` | `short`, `stayed_pct`, `shown_in_feed`, traffic `shorts_feed` | Share who stayed past the opening. Feed displays give exposure context. [Shorts report](https://support.google.com/youtube/answer/12942217?co=YOUTUBE._YTVideoType%3Dshorts&hl=en) |
| `retention` | `short`, `apv_pct`, `engaged_views` | Average percentage viewed among those who stayed. Preserve reported values over 100%. [Metric definitions](https://support.google.com/youtube/answer/12220281?hl=en) |
| `click` | `video`, `ctr_pct`, `impressions` | Use Studio’s CTR for registered thumbnail impressions. Total views include other sources. [CTR FAQ](https://support.google.com/youtube/answer/7628154?hl=en) |

### Fictional devlog example

```csv
video,theme,match,channel,game,format,days,traffic,seconds,stayed_pct,shown_in_feed,apv_pct,engaged_views
mock1,diary,a,fictional,demo,short,7,shorts_feed,20,51,1200,72,612
mock2,challenge,a,fictional,demo,short,7,shorts_feed,21,57,980,75,559
mock3,diary,b,fictional,demo,short,7,shorts_feed,18,63,1510,69,951
mock4,challenge,b,fictional,demo,short,7,shorts_feed,18,67,1220,75,817
mock5,diary,c,fictional,demo,short,7,shorts_feed,23,48,890,90,427
mock6,challenge,c,fictional,demo,short,7,shorts_feed,22,53,925,94,490
```

The paired medians favor testing another challenge. Stayed to watch differs by +5 percentage points and average percentage viewed by +4. Three matches leave substantial uncertainty. These observations cannot establish cause or predict wishlists.

## How to interpret the suggestion

The first theme is the baseline. Omitting `--theme` includes every label alphabetically. Each set counts once. The two rates share uploads, while only engaged views contribute to viewing depth. A missing candidate, missing metric, zero exposure or duration difference over 20% removes the **whole set from both metrics**. Review exclusions for bias.

The devlog default uses a practical margin of 2 percentage points. Choose `--suggest-above PP` before analysis to change it or request advice in single-metric modes. `--evidence-only` disables advice. A retest needs two candidates, at least three complete sets, none excluded, and at least `--min-count` observations per count (default 100). These editorial safeguards imply no statistical significance.

- A signal needs the same direction in every set and a median beyond the margin after removing any one set.
- If the opening signal is clear and viewing depth agrees or stays within the margin, consider testing that theme again.
- If every opening difference lies within the margin, a clear secondary signal can suggest a viewing-depth test only.
- Conflicting or unstable results leave the choice open. Offer two grounded story ideas and let the developer decide.

