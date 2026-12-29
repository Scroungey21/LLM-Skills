# Sound Events - {{NAME}}
(Every sound the game makes is a named event in ONE table in code. This file documents it. Rules: references/audio.md. Where the sounds come from is the owner's answer on the Policy line.)

Policy: <<FILL CC0 (default) | code | mix, with which side leads; the user's words>>
Licence floor chosen with the user: <<FILL>>
Audio feel (user's words): <<FILL>>

## Scope sweep
Play calls found by grep on <<FILL date>>: <<FILL count>> in <<FILL count>> files (re-grep when code changes).

## Events
| Event | Trigger (script + function) | Family (folder + prefix) | Grades (light/med/heavy) | Level (dB) | Pitch range | Bus | Loop? | Source ids | Picked by owner? |
|---|---|---|---|---|---|---|---|---|---|
| <<FILL>> | | | | | | | | | no |

## Music slots (the user can swap files without touching code)
| Slot | When it plays | File path | Loop | Source and licence |
|---|---|---|---|---|
| menu | | | yes | |
| in-run (stage 1) | | | yes | |
| results win / lose | | | stinger + loop | |

## Source ledger (one row per recording; mirrors CREDITS.md)
| Title (as on the page) | Author | URL | Licence | Date read | Local path | Hash | Used by |
|---|---|---|---|---|---|---|---|

## Gaps (need a download approval)
| Event | What is missing | Candidates (title, URL, licence, size, fit) | Approved? |
|---|---|---|---|

## Rejected sources (measured reason)
| Source | Reason |
|---|---|

## Spatial and acoustic routing (when applicable)
| Event ID | Emitter / contact | Dry bus | Spatial mode / range | Obstruction / room send | Variant / cooldown | Priority / voice limit |
|---|---|---|---|---|---|---|

| Output route | Actual backend / layout | HRTF or discrete / fold-down | Test capture | Physical listening status |
|---|---|---|---|---|

List QA-only calibration signals separately from emitted gameplay assets. A rendered multichannel file does not constitute physical listening evidence.
