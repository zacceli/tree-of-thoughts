"""Rebuild both figures from the worked example and the generated results table."""
from pathlib import Path as P
summary = P('results/luna94_fixed/RESULTS.md').read_text()
table = summary.split('\n\n')[2]
diagram = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 310"><rect width="700" height="310" rx="14" fill="#eff6fa"/><path d="M350 45V60H180V260M350 60H520V260" stroke="#44828b" stroke-width="3" fill="none"/>']
nodes = [
    (350,28,'Start · 2, 3, 4, 6','#16334c'),
    (180,100,'2 + 3 = 5','#245376'), (520,100,'3 × 4 = 12','#245376'),
    (180,169,'5 ÷ 4 = 5/4','#245376'), (520,169,'6 × 2 = 12','#245376'),
    (180,258,'6 and 5/4 · No solution','#994630'), (520,258,'12 + 12 = 24','#07695c')]
for x,y,label,color in nodes:
    diagram.append(f'<rect x="{x-150}" y="{y-22}" width="300" height="46" rx="8" fill="{color}"/><text x="{x}" y="{y+8}" text-anchor="middle" font-family="Arial" font-size="21" fill="white">{label}</text>')
P('branches.svg').write_text(''.join(diagram)+'</svg>')
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 690 348"><rect width="690" height="348" fill="#f4f8fa" rx="12"/><g font-family="Arial" fill="#15364a" font-size="17"><text x="20" y="34" font-weight="bold">Valid solutions · 282 trials per method</text>']
for i,line in enumerate(table.splitlines()[2:]):
 a=[v.strip() for v in line.split('|')[1:]]
 y=58+i*46
 svg.append(f'<text x="20" y="{y+18}">{a[0]}</text><rect x="190" y="{y}" width="390" height="24" fill="#deeaef"/><rect x="190" y="{y}" width="{390*int(a[4])/282}" height="24" fill="{("#00766a" if i==0 else "#295675")}"/><text x="600" y="{y+18}">{a[5]}</text>')
P('success.svg').write_text(''.join(svg)+'</g></svg>')
