# LineDesk | Internal Operations Assistant

Fouad Chafi · AI Architecture Design · MLOps MENA Academy · Eng. Sameh Amin · 25 December 2026

An employee asks what to do after a missed installation, follows up about escalation, then checks an order. The system uses approved policy text for instructions and a scoped read for status. All policies, identities and orders are fictional.

**[Watch the demo (3 min 18 s)](poc/demo.webm)** · [Architecture document](capstone/architecture-document.pdf) · [Walkthrough slides](capstone/walkthrough-slides.pdf)

In Google Drive, open the poc folder and select demo.webm directly if relative links do not resolve. The silent video replays recorded Python command output with captions and edited reading time. Open locally in a WebM-capable browser if preview is unavailable.

## Run locally

Use Python 3.10+ with SQLite. No API keys, external packages, internet connection or GPU required. From the extracted repository root, run the following commands. On Windows, py can replace python.

~~~sh
cd poc
python assistant.py "missed visit" "what if it happens again?"
python assistant.py "order FO-101" "order FO-202"
python assistant.py --user omar "order FO-202"
python assistant.py --user lina "invoice dispute" "order FO-101"
python assistant.py --outage "order FO-101" "damaged cable"
python evaluate.py
~~~

Run python assistant.py without questions for an interactive session. Enter quit to stop. Each process starts an empty history. The [test runner](poc/evaluate.py) exits with status 1 on a mismatch. Compare with [recorded results](poc/results.txt).

| Fixture | Expected behavior |
|---|---|
| Maya, north operations | Reads FO-101, cannot see FO-202 or finance rules |
| Omar, south operations | Reads FO-202, cannot see FO-101 |
| Lina, north finance | Reads FIN-04, has no order scope |
| Follow-up in same process | OPS-12 v3 changes from rescheduling to escalation |
| Unknown or tied topic | Abstains and requests clarification |

## Demo chapters

| Time | Evidence |
|---|---|
| 00:00 | Cited rule, same-session follow-up, fresh conversation |
| 00:54 | Live lookup against the mock database and region checks |
| 01:48 | Finance visibility and role denial |
| 02:24 | Refused write and simulated outage |
| 03:00 | Ten deterministic checks |

## Design map

| Rubric | PDF pages | Supporting artifact |
|---|---|---|
| A · Goals, NFRs, four ADRs, privacy and ARB | 1–2, 8 | Pilot scorecard and pending review checklist |
| B · Context | 2 | [C1 SVG](diagrams/C1-context.svg) · [edit](diagrams/C1-context.drawio) |
| B · Deployment | 3 | [C2 SVG](diagrams/C2-deployment.svg) · [edit](diagrams/C2-deployment.drawio) |
| B · Offline and online components | 4 | [C3 SVG](diagrams/C3-dual-path.svg) · [edit](diagrams/C3-dual-path.drawio) |
| C · Data, history, latency and sizing | 4–6 | Token budget and cost assumptions |
| D · Security and evaluation | 7–8 | [Local results](poc/results.txt) and proposed release gates |
| E · Agent extension | 8 | Read-only tool, gateway and supervisor workflow |

Open drawio files in diagrams.net. C1 treats LineDesk as one system. C2 shows deployable units. C3 expands the router, retriever and output guard inside LineDesk API, alongside their dependencies.

## Prototype limits

[assistant.py](poc/assistant.py) filters approved clauses by role, ranks by exact keyword overlap, selects a verbatim answer and attaches the revision. It stores the last topic per actor and session. The order tool runs a fixed parameterized SELECT. The test user switch simulates claims and is unsuitable for authentication. Keyword refusals are illustrative and do not cover arbitrary paraphrases. The in-memory database permits history writes and does not implement production database grants.

The proposed vector search, model gateway, independent judge, telemetry, SSO and approval executor are outside this local slice. The 200-case benchmark, latency, availability, cost and business outcomes are planning targets. No personal or operational data should be loaded into the lab.

## References

- Course handbook supplied with the assignment and session resources, especially the Session 6 study guide on orchestration, evaluation and GPU capacity.
- [SDAIA guidance for controllers and processors](https://dgp.sdaia.gov.sa/wps/wcm/connect/f579bc32-fda8-47bd-bc6f-66b8cb77985c/ENG-Guide%2Bto%2Bthe%2Bsaudi%2BPDP%2Blaw%2Bfor%2Bcontrollersprocessors.pdf?CONVERT_TO=url&MOD=AJPERES). Saudi PDPL is a design assumption for this fictional deployment. The checklist requires local review.

