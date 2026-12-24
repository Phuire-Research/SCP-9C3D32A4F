# MTK, PhuirE Research, public@scp-origin.com. SPDX-License-Identifier: MIT
"""Compares a filled-in blind_sheet.csv with the paper's coding. python3 score_blind_sheet.py my_sheet.csv"""
import csv, os, sys
here=os.path.dirname(os.path.abspath(__file__)); key={r["time_pacific_dec_18"]:r["code"] for r in csv.DictReader(open(os.path.join(here,"answer_key_open_last.csv")))}
mine={r["time_pacific_dec_18"]:r["your_code"].strip().lower() for r in csv.DictReader(open(sys.argv[1]))}; codes=("technology","art","both","neither")
bad=[t for t in key if mine.get(t) not in codes]
if bad: sys.exit("Use technology, art, both or neither for: "+", ".join(bad))
n=len(key); agree=sum(mine[t]==key[t] for t in key)/n; chance=sum(sum(v==c for v in mine.values())*sum(v==c for v in key.values()) for c in codes)/n**2
print(f"agreement {agree:.0%} over {n} messages; Cohen's kappa {(agree-chance)/(1-chance) if chance<1 else 1:.2f}")
print("last message before the first flip (02:00:11):", mine["02:00:11"], "| paper:", key["02:00:11"]); print("last message before the second flip (13:18:58):", mine["13:18:58"], "| paper:", key["13:18:58"])
for t in key:
    if mine[t]!=key[t]: print("differs at", t, "you:", mine[t], "paper:", key[t])
