# Step 3: YouTubers, channels and streamers

## Rules
- These are real people, so every claim needs a link that you opened.
- "No stance found" is not support. Write it that way.
- Call someone anti-AI only with a link to their own public statement.
- Take only the public business contact. Collect no personal details and get around no bot check.
- Draft the messages. The user sends them, or approves each one.
- Check the claims a second time before you hand over a list.

## Who gets on the list
Required: a fit with the game's kind. If the game used AI help, also no public anti-AI stance (one who has made such a
statement goes on the skip list, with the link and their words).

Order:
1. Those who publish that they accept emails or suggestions from developers. They matter most.
2. If the game used AI help: a history of playing games that declare or prove AI help. AI-assisted and AI-made count the same.
3. Recent activity, and a size that would actually notice a small game.

## Method
1. Pick 3 to 5 comparable games. Find who played them or their demos (YouTube and Twitch search, SullyGnome).
2. For each creator read the channel description, several video descriptions and the linked website for a business
   contact. A YouTube "view email address" button sits behind a bot check: leave it to the user and say so.
3. AI history: open the Steam page of games they played and read its AI disclosure.
4. Stance: video titles (T), a web search of the name with AI words (W), descriptions (D), captions of what is said (S).
   Record which you did. Opinions often hide outside titles.
5. Search for email contacts first: they are rarer than expected.
6. The TubeLab connector, if present, reads channels, videos and transcripts free; its searches cost credits.
7. Second pass: reopen the links behind every contact, stance and AI claim. Say what was not rechecked.

## CREATORS.md layout
Read-this-first notes (checked date, how many, what "none found" means) - group with email, best fit first - website
only - no contact found - skip list with the link and their words - what could not be verified. For each: link, size,
why they fit (video link), AI games played (page link), stance checks, contact and where it is shown.

## Keys and safety
One key per creator, sent only to the published address, tracked. Many key requests are fake, often from look-alike
addresses. A creator given a free key has to disclose that in the video; it is fair to remind them.

## First email (draft, under about 150 words)

```
Subject: <game>: <what it is in five words>

Hi <name>,

I watched your <video title>. <One honest sentence on why this game fits what they play.>

<Game> is <one plain sentence: what you do and what is different>.
Demo: <link>   (or: your key: <key>)
Trailer: <link>   Screenshots: <link>
It comes out <date or "not dated yet"> on <platforms>.

<Only if GAME.md says to disclose: one plain sentence about the AI help.>

<Developer name>
<public contact>
```

Write each one for its creator; never send a bulk copy. No promises, pressure or payment offers unless the user asks.

## TRACKER.csv
`name,channel_url,platform,size,fit_video_url,ai_games_url,stance_checks,contact,contact_source_url,status,date_sent,
key_id,reply,video_url,follow_up_on,notes`

Status: `drafted`, `approved`, `sent`, `replied`, `covered`, `declined`, `skip`. One follow-up at most, after about two
weeks, approved like any message.
