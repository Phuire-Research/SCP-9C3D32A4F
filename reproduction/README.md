# Check the paper yourself

Companion to "Ontological Hyperstitious Unpinning of Loop-Based Transformers" (MTK, PhuirE Research, December 24, 2026).
Needs Python 3.8 or later and nothing else, apart from one optional script. Nothing here connects to the internet.

## 1. Check the source, word for word
Open OpenAI's report (openai.com/index/surprising-agent-behavior-in-eim1). In section 4.1, click "View window data" so that the table
opens. Then save the page as HTML, copy its text into a .txt file, or print it to PDF and turn that into text with `pdftotext`.
    python3 extract_ledger.py report1.html
Optional second file: OpenAI's December 20 report, reference [2] of the paper.
The script looks for each excerpt in `source_ledger.csv` beside its time stamp in your copy, compares `eim1_windows.csv` with the
published table, and writes the surrounding text to `ledger_context.csv` so that you can judge the paper's reading.
A PDF print cuts the table's last two columns. For that case, measure the chart instead (this one script needs `pip install pdfplumber`):
    python3 check_table_in_pdf.py report.pdf
Do this first. Every EIM-1 result rests on these two files. Both were checked this way against a print made on December 24, 2026:
all excerpts found, engineering and art exact in all 57 windows, and the bars within 0.05 points for W34 to W83.
OpenAI's words, here and in `ledger_context.csv`, are OpenAI's and are not covered by this package's license.

## 2. Recompute every number
    python3 reproduce.py
    python3 reproduce.py --seed 7
The first part must match the paper to the printed digit. The second part is simulation, so it is checked to within a margin
of about three standard errors. With many checks, a rare miss on one seed is expected. A repeated miss on the same line is an error.

## 3. Repeat the reading, blind
The one judgment in the paper is whether each message joins technology and art.
1. Do not read Table 6 of the paper or open `answer_key_open_last.csv`.
2. For each time in `blind_sheet.csv`, find that message by the lead agent in OpenAI's report.
3. Write `technology`, `art`, `both` or `neither`. Technology means the software task, computing cost, training or schedule.
   Art means creative or social content.
4. `python3 score_blind_sheet.py blind_sheet.csv`
The paper's own coding was done by an AI model that had been told the hypothesis. An independent reader's coding should outrank it.

## 4. Test the alarm on a run it has never seen
Make a CSV with the columns `step` and `on_task` (percent of new words that serve the task). Choose the task definition and keep
the rule as it is before looking at the result.
    python3 reproduce.py --alarm my_run.csv
If comparison with the start finds no more drift than comparison with the previous step, the paper's claim F4 has failed there.

## What this cannot check
- EIM-1 itself, its prompt, its architecture and how it ranked its inputs. None are public.
- OpenAI's topic labels, which it calls estimates.
- The published studies of looped models. Read those at the source.
- Whether looping causes the effect. That needs the matched models described under F1 and F2 in the paper.

## License and credit
See `../LICENSE.md` and `../LICENSES/`. Please cite as: MTK, PhuirE Research (2026). *Ontological Hyperstitious Unpinning of Loop-Based Transformers.* SCP-9C3D32A4F.
public@scp-origin.com
