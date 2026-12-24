# MTK, PhuirE Research, public@scp-origin.com. SPDX-License-Identifier: MIT
"""Checks the paper's source ledger, word for word, against your own copy of OpenAI's report.
  1. Open the report. Click "View window data" in section 4.1 so that the table opens. Then save the page as HTML, or copy
     all of its text into a .txt file, or print it to PDF and run: pdftotext report.pdf report.txt
  2. python3 extract_ledger.py report1.html [report2.html]
     Report 1 is reference [1] of the paper and report 2, optional, is reference [2].
It says whether each quoted excerpt stands in your copy, compares the data table, and writes ledger_context.csv with the
surrounding text and the SHA-256 of the copy. No model reads or rewrites anything. Python 3.8 or later, no other packages,
no internet."""
import csv, hashlib, html.parser, os, re, sys, unicodedata
HERE=os.path.dirname(os.path.abspath(__file__)); BEFORE,AFTER,NEAR=200,500,900
class Text(html.parser.HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.out=[]; s.skip=0
    def handle_starttag(s,t,a): s.skip+=t in("script","style","noscript"); s.out.append(" ")
    def handle_endtag(s,t): s.skip-=(t in("script","style","noscript") and s.skip>0); s.out.append(" ")
    def handle_data(s,d):
        if not s.skip: s.out.append(d)
def even(t):
    """Undoes typesetting only: joined letters, kinds of space, curly quotes and long dashes. Words are left alone."""
    t=unicodedata.normalize("NFKC",t)
    for a,b in zip("‘’“”–—‑\u2010","''\"\"----"): t=t.replace(a,b)
    return re.sub(r"\s+"," ",t)
def load(path):
    raw=open(path,"rb").read()
    if raw[:4]==b"%PDF": sys.exit("Turn the PDF into text first: pdftotext report.pdf report.txt")
    t=raw.decode("utf-8","replace")
    if re.search(r"<(html|body|div|p)\b",t[:20000],re.I): p=Text(); p.feed(t); t="".join(p.out)
    return hashlib.sha256(raw).hexdigest(), even(t)
def find(text, words):
    """Spaces may fall differently next to punctuation in a web page, so they are optional there."""
    pattern=r"\s*".join(re.escape(x) for x in re.findall(r"\w+|[^\w\s]",even(words)))
    return [m.start() for m in re.finditer(r"(?<!\w)"+pattern if words[0].isalnum() else pattern,text)]
def table(text):
    """Rows such as 'W78 4.4% 58% 0% 83.6% 0% 16.4%': the first figure is engineering in all words, the last four are the new words."""
    rows={}; marks=[(m.start(),m.end(),int(m.group(1))) for m in re.finditer(r"\bW\s?(\d\d)\b",text)]
    for n,(a,b,w) in enumerate(marks):
        stop=marks[n+1][0] if n+1<len(marks) else b+200
        v=[float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*%",text[b:min(stop,b+200)])][:6]
        if len(v)==6 and w not in rows: rows[w]=v
    return rows
def main(paths):
    copies={str(n):load(p) for n,p in enumerate(paths,1)}; good=bad=0
    for n,(sha,_) in copies.items(): print(f"SHA-256 of your copy of report {n}: {sha}")
    with open("ledger_context.csv","w",newline="",encoding="utf-8") as f:
        out=csv.writer(f); out.writerow(["entry","report","exact_words","paper_says","result","surrounding_text","copy_sha256"])
        for r in csv.DictReader(open(os.path.join(HERE,"source_ledger.csv"),encoding="utf-8")):
            if r["report"] not in copies: continue
            sha,text=copies[r["report"]]; key=r["exact_words"] or r["find"]; at=find(text,key)
            when=find(text,r["find"]) if r["find"] else []
            if when and at: at=[i for i in at if any(-NEAR<i-w<NEAR for w in when)] or ["far"]
            ok=bool(at) and at!=["far"] and bool(when or not r["find"]); good+=ok; bad+=not ok
            result="found" if ok else "words MISSING" if not at else "NOT NEAR TIME" if at==["far"] else "time MISSING"
            out.writerow([r["entry"],r["report"],r["exact_words"],r["paper_says"],result," [...] ".join(text[max(0,i-BEFORE):i+AFTER] for i in at[:3] if i!="far"),sha])
            print(f"{result:<14} {r['entry']:>3}  {r['find']:<18} {key[:70]}")
    print(f"{good} of {good+bad} entries found. Read ledger_context.csv and judge whether paper_says is a fair reading.")
    page=table(copies["1"][1]); data={int(r["window"]):r for r in csv.DictReader(open(os.path.join(HERE,"eim1_windows.csv")))}; off=0
    if not page: print("Data table: not in your copy. Open \"View window data\" on the page before saving it."); return 1
    for w,r in data.items():
        want=[float(r[k]) for k in ("engineering_share_of_all_words","engineering","art_social","both","operations_other")]
        got=page.get(w); got=got and [got[0]]+got[2:]
        if got!=want: off+=1; print(f"W{w}: data file {want}, your copy {got}")
    print(f"Data table: {len(data)-off} of {len(data)} windows agree exactly with your copy"); return 1 if bad or off else 0
if __name__=="__main__":
    if len(sys.argv) not in (2,3): sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
