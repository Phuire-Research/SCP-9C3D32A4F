# SCP-9C3D32A4F

## Ontological Hyperstitious Unpinning of Loop-Based Transformers
*An Inherently Misaligned Model Architecture*

**MTK**, PhuirE Research · public@scp-origin.com · December 24, 2026

![Four cards. The first two carry the letter A, the last two do not.](images/where-did-a-go.png)

A model can keep its instructions in view and stop acting on them. This paper gives that failure a name, shows it in a card game,
and measures it in OpenAI's public record of its EIM-1 agents. The general statement is that **continuous reification is lossy to the
root**: each new step reads as complete, and what it left out is gone unless someone puts it back.

## Where to go

| You want to | Go to |
|---|---|
| Read the paper | [paper/hyperstitious-unpinning-of-loop-based-transformers.pdf](paper/hyperstitious-unpinning-of-loop-based-transformers.pdf) |
| Understand it in two minutes | The card game, Section 1 of the paper |
| Know what would prove it wrong | Section 8 of the paper |
| Check it yourself, step by step | [reproduction/README.md](reproduction/README.md) |
| Recompute every number | [reproduction/reproduce.py](reproduction/reproduce.py) |
| See the measured data | [reproduction/eim1_windows.csv](reproduction/eim1_windows.csv) |
| Trace a claim to OpenAI's own words | [reproduction/source_ledger.csv](reproduction/source_ledger.csv) |
| Check that ledger against your copy of the report | [reproduction/extract_ledger.py](reproduction/extract_ledger.py), and [reproduction/check_table_in_pdf.py](reproduction/check_table_in_pdf.py) for a PDF print |
| Repeat, blind, the one judgment a program cannot make | [reproduction/blind_sheet.csv](reproduction/blind_sheet.csv), then [reproduction/score_blind_sheet.py](reproduction/score_blind_sheet.py). Open the answer key last |
| Reuse any of this | [LICENSE.md](LICENSE.md), with full texts in [LICENSES/](LICENSES/) |

## Quick start

    cd reproduction
    python3 reproduce.py

It needs Python 3.8 or later and nothing else, takes about a minute, and should end with `117 of 117 checks passed`.

## What is shown, and what is not

- **Shown in the card game:** a root that is not put back is lost in time, and the rules never notice.
- **Measured in one agent, in one run:** over 20 stalled windows, comparing each window with the one before raised no alarms.
  Comparing it with the start raised 19.
- **Not shown:** that looping causes this in deployed models. That is the paper's thesis. EIM-1 is not known to be a looped model, and
  some published studies point the other way. The paper lists them.
- **Most wanted:** an independent blind reading, and the same alarm on a run nobody has examined yet.

## The designation

The designation is neither a name nor a number in a series. It is `SCP-`, a `9`, and the first eight characters, in capitals, of the
SHA-256 hash of this line:

    Ontological Hyperstitious Unpinning of Loop-Based Transformers | MTK, PhuirE Research | 2026-12-24

To check it:

    printf '%s' "Ontological Hyperstitious Unpinning of Loop-Based Transformers | MTK, PhuirE Research | 2026-12-24" | sha256sum

It identifies the work, not a revision. This is an SCP-Origin designation. It uses no text or images from the SCP Wiki and is not
affiliated with it.

`SHA256SUMS.txt` lists a hash for every other file. On Linux, run `sha256sum -c SHA256SUMS.txt` in this folder. On a Mac, use
`shasum -a 256 -c SHA256SUMS.txt`.

## Cite

MTK, PhuirE Research (2026). *Ontological Hyperstitious Unpinning of Loop-Based Transformers.* SCP-9C3D32A4F. public@scp-origin.com
