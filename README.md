# Analyste IA: from annual report to one-page equity note

[![Tests](https://github.com/gabinebyklein/analyste-ia/actions/workflows/tests.yml/badge.svg)](https://github.com/gabinebyklein/analyste-ia/actions/workflows/tests.yml) · [Version française](README.fr.md)

Turns a listed company's annual report (492 pages for LVMH) into a **one-page analysis**: key figures, DCF and peer valuation, strengths, points to watch.

**The principle: the AI reads, the code calculates, and nothing is taken on trust.**

**[Try the live version, with an adjustable DCF](https://analyste-ia.vercel.app)** (interface in French)

![Analyste IA](captures/accueil.jpg)

## How it works

| Step | Done by | Safeguard |
|---|---|---|
| 1. Extract the text, page by page | Python (PyMuPDF) | page numbers are kept |
| 2. Read the financial statements | Claude | every figure comes back **with its page**; Python rejects it unless it is written as is on that page |
| 3. Cross-check with the official filing | Python | figures compared with the company's **ESEF** filing |
| 4. Ratios, DCF, peers, sensitivity | Python | assumptions written and justified in `hypotheses/*.yaml` |
| 5. Write the analysis | Claude | receives calculated figures only; Python checks every number in the text; no buy or sell advice |

## Results (2025 financial year)

| Company | Figures verified on their page | Match with the ESEF filing | Perpetual growth implied by the price | Note |
|---|---|---|---|---|
| LVMH | 66 / 66 | 22 / 22 | 0.2% | [PDF](rapports/lvmh-2025/fiche-lvmh.pdf) |
| Hermès | 38 / 38 | 24 / 24 | 4.6% | [PDF](rapports/hermes-2025/fiche-hermes.pdf) |
| Danone | 30 / 30 | 8 / 8 | −1.0% | [PDF](rapports/danone-2025/fiche-danone.pdf) |

The reverse DCF (last figure) shows the growth the market price already assumes. It is often more telling than a target price.

## Run it

```bash
pip install -r requirements.txt pytest
python -m pytest tests                                 # no API key needed

cp .env.exemple .env                                   # then add your Anthropic API key
swiftc -O -o outils/html2pdf outils/html2pdf.swift     # macOS, once
# put the annual report PDF in rapports/<company-year>/, then:
python -m analyste rapports/lvmh-2025 hypotheses/lvmh-2025.yaml
```

The tests feed the checker invented, misplaced and contradictory figures, which must all be rejected, and recompute the three published valuations.

## Limits

- Statements are located by their French titles, so it reads French issuers' reports.
- The DCF is deliberately simple: five-year projection, Gordon terminal value, IFRS 16 leases treated as operating costs.
- Peer multiples come from Yahoo Finance; outliers (EV/EBITDA above 40, P/E above 60) are dropped.

---

Personal project by Gabin Eby Klein, designed and directed with Claude. **Educational: not investment advice.**
