import argparse
from pathlib import Path
import fitz
p=argparse.ArgumentParser()
p.add_argument("pdf")
p.add_argument("--out",default="data/processed")
a=p.parse_args()
src=Path(a.pdf); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
doc=fitz.open(src); parts=[]; low=[]
for n,page in enumerate(doc,1):
    text=page.get_text("text")
    parts.append(f"\n\n===== PAGE {n} =====\n{text}")
    if len(text.strip())<30: low.append(n)
target=out/(src.stem+".txt")
target.write_text("".join(parts),encoding="utf-8")
print(f"Extracted {len(doc)} pages to {target}; pages needing OCR/review: {low}")
