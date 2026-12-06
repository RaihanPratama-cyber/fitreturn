# FitReturn — HackTheFashion Global'26 (Try-On Commerce)

Online fashion returns are mostly a fit-confidence problem. FitReturn pairs
the Clothsy AI try-on API with explainable size guidance and a return-risk
score, so a shopper sees themselves in the garment AND knows which size to
order, instead of bracketing three sizes and returning two.

## What it does
- Size recommendation from chest measurement + fit preference, with
  confidence and a between-sizes flag.
- Return-risk score for the chosen size; a completed try-on lowers it.
- Outfit coherence check (colour families, formality clash, never-worn).
- Clothsy try-on client with consent + adult gates. Key from
  CLOTHSY_API_KEY env only, never in browser code or repo. Without a key it
  runs a deterministic mock so judges can test the full flow free.

## Run
python3 fitreturn.py
Tests: python3 -m pytest tests -q  (12 tests)

## Responsible use
Only consented adult photos. No minors, no deceptive content.
AI disclosure: AI assisted brainstorming, drafting and code; reviewed and
tested by the entrant. The try-on generation itself is Clothsy AI.
