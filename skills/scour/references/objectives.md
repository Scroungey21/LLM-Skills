# Worked examples

Each starts with `python scour.py init RUN ...`; the loop is the same. `yt-dlp` is needed for transcripts.

## YouTube concepts

```
init RUN --type youtube --diverge --evolve --objective "Video concepts about everyday systems" \
     --constraint "made with 3D animation, no presenter"
video RUN <url of an outlier> --comments 300
```
Look for videos far above their channel's usual views, repeated questions in comments, formats that work in
another language or niche and not yet in this one. Bank hooks, formats and emotions as components. Views of
others are evidence of interest, never a forecast for yours.

## Websites and SEO

```
init RUN --type application --objective "A content site a single person can maintain"
```
Collect real questions (Stack Exchange, forums, "people ask"), who ranks now and how weak they are, and how
the site would earn. Search volume you did not retrieve from a data source is not a number you may state.

## Web apps and SaaS

Mine complaints and workarounds (issues, reviews, "is there a tool"), then pricing pages of the
alternatives, then shut-down predecessors and why. Willingness to pay needs evidence of paying.

## Steam software

```
init RUN --type steam --evolve --objective "Desktop utility worth selling on Steam"
collect RUN steam-search "overlay"
collect RUN steam-reviews 1568050
```
Also check what Steam's client already does, store eligibility rules and fees from Valve's own pages, and
whether the thing earns repeat use.

## Game concepts

```
init RUN --type game --diverge --evolve --objective "A small game one person can ship in three months"
```
Read negative reviews of near neighbours, jam entries, dead Early Access pages. Components: core verb,
pressure, social hook, content source, production limit.

## Game SEO and store visibility

Study store pages, tags, capsules, festivals and search suggestions of comparable games; record which
claims about the ranking systems come from the platform and which are folklore.

## Organic global player acquisition

```
init RUN --type game --objective "Reach players for <game> without paid ads" --constraint "zero budget"
```
Per country and language: where players of the neighbours gather, community rules on self-promotion,
creators who cover games this size, local platforms. No spam, fake reviews or bought engagement.
