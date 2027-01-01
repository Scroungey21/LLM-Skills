# Information verification (canonical, any channel)

Owner of this procedure: this file. references/qa-gates.md section 3 keeps the threshold table and points here.
Tools: tools/verify/check_claims.py (two-source gate, hedging, volatile facts). Schemas: below.

## Claim categories (record one per claim, never narrate one as another)
- fact: established and checkable against a primary or authoritative source.
- vendor_claim: what a company or product says about itself.
- attributed: what a named person or body said or reported ("the log records", "according to the report").
- inference: a conclusion the team drew from facts. Never marked verified.
- opinion: a judgement. Never marked verified.

## The rules
1. Two-source rule: every fact, vendor_claim and attributed claim cites two or more sources from two or more different publishers.
2. Primary first. Records, filings, papers, official documents, manufacturer documents, first-hand photographs and
   footage from the event. Secondary reporting explains and cross-checks; it does not stand alone.
3. Volatile facts (prices, counts, rankings, dates of current state, "latest" claims) carry a qualification: the
   date, the geography, the conditions, the version. Numbers without conditions mislead.
4. Disputed facts are hedged in the narration ("reportedly", "according to the 1961 log") and say where the dispute is.
5. Recheck high-risk claims and URLs immediately before audio generation and again before final metadata.
   An unresolved blocking flag stops the pipeline.
6. Never invent figures, quotes, screenshots or "illustrative" evidence presented as documentary material.
7. Reproduce any number from its data, not from prose: keep a numbers ledger (claim -> source -> retrieval status).
8. For cyber or security topics: separate observed events, capability, proof of concept and speculation; state impact
   boundaries; never write operational exploit steps.
9. Living people: no unsourced claims, no accusations, no identification beyond the public record.

## Schemas
sources.json: { "S1": { "title", "publisher", "url", "tier": "primary|secondary|tertiary", "retrieved": "YYYY-MM-DD" } }
facts.json:   { "facts": [ { "id", "text", "category", "sources": ["S1","S2"], "volatile": bool,
                            "qualification": "", "status": "verified|unverified|disputed", "hedge_in_narration": bool } ] }

## Checking the sources

For footage use [capture and evidence](capture-and-evidence.md) to classify the shot first. The gate checks the record. A human still has to compare the claims with the actual material and spot syndicated reports, summaries of the same press release and copies under another domain. Count each original once. Keep unresolved leads outside the factual narration.

Supply distinct HTTP(S) destinations and publisher names. Query tracking, fragments and common YouTube share links can point to the same item. Each citation needs a real retrieval date no later than the review date. A fact, vendor claim or attribution must be verified or explicitly disputed with a narration hedge. Mark opinion and inference separately.

## Gate
Run: python tools/verify/check_claims.py --sources sources.json --facts facts.json --as-of YYYY-MM-DD --csv claims.csv
Exit 1 on any fail. Warnings (stale sources) do not block but are written to the QA report.

## Bite tests (the gate must reject these)
tests/fixtures/facts-bad.json fails five rules: one source, two sources from one publisher, a volatile fact without
qualification, an unhedged dispute, and an inference marked verified. Run it after any change to the gate.
