---
id: interface-widgets
status: ready
recipes: [09, 17, 18, 19, 33]
formats: [documentary-long-form, short-vertical]
---
# Interface widgets

## Can do
Identity scans, location scans, verification-code cards, phone screens with messages, and a person
studied through floating panels. Used for technology, security and scam explainers.

## Directives
1. Interfaces are original designs. No real app or brand UI (recipe 33 says so explicitly).
2. For scam and hacking topics, show the concept on screen, never an operational detail: no real
   login flow, no real codes, no working identifiers. Use placeholder numbers (555) as recipe 19 does.
3. Do not copy a logo from a reference (recipe 19).
4. Panels sit at different depths in 3D (recipe 09). A flat overlay fails the parallax check.
5. Approval frame: check the still against the reference at 4K (recipes 17-19).

## Gates
- UI-1: no real app or brand UI.
- OPS-1: no operational detail on screen. Bite test: a real-looking code must fail.
- PHONE-1: placeholder numbers only.

## Render
Blender with Cycles for the glass and glow. Shared render rules apply.
