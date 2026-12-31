# Sources

## Adapters (public APIs)

`scour.py collect RUN <name> "query" [--pages N] [--option key=value]`

| Name | Gives | Options |
|---|---|---|
| hackernews | stories and comments | |
| github, github-issues | repositories; issues and pull requests | |
| stackexchange | questions | site=gaming, gamedev, softwarerecs... |
| wikipedia | article snippets | language=de, ja, ar... |
| openalex | papers (titles only) | |
| steam-search | store items | language=, country= |
| steam-reviews | reviews; the query is the app id | |
| apple-apps | app listings | country= |
| x-recent | recent posts on X | needs your own paid key in `SCOUR_X_TOKEN`; never tried live |

Only `x-recent` needs a key. Reading posts on X is billed per post, so use it only when the user agrees
to the cost. Third-party guides reported in 2026 that Reddit blocks unauthenticated JSON and has closed
new API sign-ups, so there is no Reddit adapter.

Live-tested on 2026-12-31: github and github-issues only. The others are built from each API's documented
shape; if one fails, the error is shown and nothing is recorded as read. Unauthenticated limits are low.

## Adding a source

Put `adapters.json` in the run folder, same shape as `assets/adapters.json`: `url` with `{query}`, `items`
(path to the list), `title`, `link`, `text` (field names, or a template), `fidelity`, `type`. No code.

## Everything without an adapter

Reddit, YouTube search, TikTok and other short video, forums, marketplaces, regional platforms: use your
runtime's web search, browser or the user's connected tools, then record with `add` (or `lead --kind read`).
Only where access is permitted. A login wall or block is recorded as `inaccessible` with the reason.

## Video

`scour.py video RUN URL --comments 200` needs `yt-dlp`. It saves captions as `transcript`; without captions
it saves `metadata`. To analyse pictures, extract frames with your own tools and `add` what you actually
saw. Title and thumbnail are not the video.

## Other languages

Write queries in the language of the community, keep quotes in the original, and put the translation in
`--text`. Search the local platform, not only the global one.

## Fetching

`fetch` honours robots rules, waits between requests to one host, refuses private network addresses,
reads HTML, text and (with `pdftotext`) PDF. It does not run JavaScript; use a browser for those pages.
