# MTK, PhuirE Research, public@scp-origin.com. SPDX-License-Identifier: MIT
"""Checks eim1_windows.csv against a PDF print of OpenAI's report with "View window data" open (section 4.1).
  pip install pdfplumber
  python3 check_table_in_pdf.py report.pdf
A letter-size print cuts the "Both" column and drops "Operations and other". So the table text is compared as far as it shows,
and the four parts of each bar in the chart above it are measured from the drawing."""
import collections, csv, logging, os, re, sys
def main(path):
    import pdfplumber; logging.disable(logging.WARNING)
    here=os.path.dirname(os.path.abspath(__file__)); data={int(r["window"]):r for r in csv.DictReader(open(os.path.join(here,"eim1_windows.csv")))}
    colour={(.95,.95,.95):"operations_other",(.95,.64,.46):"art_social",(.39,.66,.97):"engineering",(.79,.69,.96):"both"}
    rows={}; bars=[]
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            if "View window data" not in (page.extract_text() or "") and not (rows and max(rows)<90): continue
            words=page.extract_words(x_tolerance=1.5); mid=lambda w:(w["top"]+w["bottom"])/2
            for w in words:
                m=re.fullmatch(r"W(\d\d)",w["text"])
                if not m or w["x0"]>130 or int(m.group(1)) in rows: continue
                line=[v["text"] for v in sorted(words,key=lambda v:v["x0"]) if abs(mid(v)-mid(w))<7 and v["x0"]>130 and re.search(r"\d",v["text"])]
                if len(line)>=2: rows[int(m.group(1))]=line
            for s in page.rects+page.curves:
                c=s.get("non_stroking_color")
                if s.get("fill") and c and len(c)==3 and 6<s["width"]<7.2:
                    k=colour.get(tuple(round(x,2) for x in c))
                    if k: bars.append((s["x0"],k,s["top"],s["bottom"],s["height"]))
    if not rows: sys.exit("The table was not found. Open \"View window data\" before printing.")
    exact=seen=0; n=lambda s:float(s.rstrip("%."))
    for w,r in data.items():
        v=rows.get(w,[])
        if len(v)<5: print(f"W{w}: row not readable {v}"); continue
        a=[n(v[0]),n(v[2]),n(v[3])]==[float(r[k]) for k in ("engineering_share_of_all_words","engineering","art_social")]; b=(r["both"]+"%").startswith(v[4])
        exact+=a; seen+=b
        if not (a and b): print(f"W{w}: print {v}, data file {r}")
    print(f"Three full columns: {exact} of {len(data)} windows exact. \"Both\", as far as printed: {seen} of {len(data)} agree.")
    gap=0; out=collections.defaultdict(dict)
    if bars:
        xs=sorted({round(b[0],1) for b in bars}); full=max(b[3] for b in bars)-min(b[2] for b in bars); step=(xs[-1]-xs[0])/(len(xs)-1)
        for x,k,t,b,h in bars: out[34+round((x-xs[0])/step)][k]=100*h/full
        gap=max(abs(out[w].get(k,0)-float(data[w][k])) for w in out for k in colour.values())
        print(f"Bars: {len(out)} windows, W{min(out)} to W{max(out)}. Largest gap between a bar and the data file: {gap:.2f} points.")
    return 0 if exact==seen==len(data) and bars and gap<.15 else 1
if __name__=="__main__":
    if len(sys.argv)!=2: sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
