# Agent models (routing table)

Decided by the user on 2026-11-28, for the anything-tplab build: budget "Balanced (Recommended)", TP writing "Opus, high (Recommended)", critic "Opus, medium (Recommended)", escalation "Yes, and report it (Recommended)". A per-job instruction from the user wins over this table.

| Task type | What it covers | Model, effort |
|---|---|---|
| Skill authoring | Writing a skill's SKILL.md, references and templates | opus, high |
| Pedagogy synthesis | Merging per-subject analyses into design rules per subject nature | opus, high |
| TP / lab writing | Designing TPs, labs and syllabi (archive redesigns and new subjects) | opus, high |
| Academic critic | The separate agent that scores TPs for educational value | opus, medium |
| Fix after critique | Revising TPs from the critic's findings | opus, medium |
| Archive reading | Reading one subject's lessons, TPs and TDs and documenting what they do | sonnet, high |
| Research and discovery | Web research: knowledge trees, level expectations, finding resources | sonnet, high |
| Verification | Checking files, links, consistency, numbers | sonnet, high |
| Writing and editing docs | README entries, handoffs, packaging notes | sonnet, medium |
| Shell, fetching and monitoring | Downloads, text extraction, file housekeeping | sonnet, medium |
| Trivial lookups | One-file reads, formatting, counting | haiku, low |

Waiting and polling (long downloads, extraction runs) use no agent: a background shell or a monitor tool.

Escalation: Claude may step a struggling stage up one tier on its own (effort first, then model) and says so in the report.
