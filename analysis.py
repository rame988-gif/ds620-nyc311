"""Run in the project folder to regenerate the dashboard and summary tables."""
import base64
from io import BytesIO
from pathlib import Path
import json
import matplotlib.pyplot as plt
import pandas as pd

data = pd.read_csv("requests.csv", dtype={"unique_key":str})
assert data.notna().all().all() and data.unique_key.is_unique
stamp = pd.to_datetime(data.created_date, errors="raise")
assert stamp.between("2025-01-01","2025-02-01",inclusive="left").all()
data["day"] = stamp.dt.day
data["hour"] = stamp.dt.hour
data["borough"] = data.borough.str.title()
counts = data.borough.value_counts()
daily = pd.crosstab(data.day,data.borough).reindex(range(1,32),fill_value=0)
hourly = pd.crosstab(data.hour,data.borough).reindex(range(24),fill_value=0)
counts.to_csv("borough_counts.csv")
daily.to_csv("daily_counts.csv")
hourly.to_csv("hourly_counts.csv")
for table in [daily,hourly]:
    assert table.sum().sort_index().equals(counts.sort_index())
ink, muted, accent = "#17364b","#647888","#a84616"
plt.rcParams.update({"font.size":11,"text.color":ink,"axes.labelcolor":ink,
                     "xtick.color":ink,"ytick.color":ink,"font.family":"DejaVu Sans"})
def plot(kind, values, focus="Citywide"):
    fig, ax = plt.subplots(figsize=(7.4,2.85), layout="constrained")
    if kind == "borough":
        v=values.sort_values()
        ax.barh(v.index,v.values,color=[accent if name==(counts.idxmax() if focus=="Citywide" else focus) else muted for name in v.index])
        for i,num in enumerate(v): ax.text(num+300,i,f"{num:,}",va="center")
        ax.set_xlim(0,v.max()*1.28)
        ax.set_xlabel("Requests during January")
    else:
        ax.plot(values.index,values.values,color=ink,lw=2)
        peak=values.idxmax()
        ax.scatter([peak],[values.max()],color=accent,zorder=3)
        ax.set_ylim(0,values.max()*1.28)
        ax.annotate(f"{values.max():,}",(peak,values.max()),xytext=(0,7),textcoords="offset points",ha="center",color=accent)
        ax.set_ylabel("Requests")
        ax.set_xlabel("Day of January" if kind=="daily" else "Hour of report, NYC local time")
        ax.set_xticks([1,5,10,15,20,25,31] if kind=="daily" else [0,4,8,12,16,20,23])
    ax.spines[['top','right','left']].set_visible(False)
    ax.grid(axis="x" if kind=="borough" else "y",alpha=.18)
    ax.set_axisbelow(True)
    buffer=BytesIO()
    fig.savefig(buffer,format="png",dpi=120)
    plt.close(fig)
    return "data:image/png;base64,"+base64.b64encode(buffer.getvalue()).decode()
views={}
for focus in ["Citywide",*counts.index]:
    d=daily.sum(axis=1) if focus=="Citywide" else daily[focus]
    h=hourly.sum(axis=1) if focus=="Citywide" else hourly[focus]
    views[focus]=dict(total=f"{d.sum():,}",daily=f"January {d.idxmax()} was busiest with {d.max():,} requests",hourly=f"The busiest reporting hour began at {h.idxmax():02d}:00",median=f"{d.median():,.0f}",charts=[plot("borough",counts,focus),plot("daily",d),plot("hourly",h)])
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NYC heat and hot-water requests</title>
<style>*{box-sizing:border-box}body{max-width:1320px;margin:0 auto;padding:24px;font:16px/1.45 system-ui;color:#17364b;background:#f5f4ee}h1{font-size:clamp(28px,3vw,43px);margin:8px 0}h2{font-size:21px;margin:0}p{margin:8px 0}header{border-top:5px solid #17364b;padding:12px 0}.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}section,.controls{background:white;padding:16px 20px;border:1px solid #d7dedf}.controls{display:flex;align-items:center;gap:24px;flex-wrap:wrap;margin:10px 0 14px}select{font:inherit;padding:4px}.summary{background:#17364b;color:white}img{width:100%;display:block}footer{margin-top:14px;font-size:14px}a{color:inherit}@media(max-width:760px){.grid{grid-template-columns:1fr}body{padding:12px}}</style>
<header><b>NYC 311 &nbsp; / &nbsp; JANUARY 2025</b><h1>Where and when did heat and hot-water reports peak?</h1><p>For 311 intake supervisors reviewing borough coverage and peak-hour staffing.</p></header>
<div class="controls"><label>Explore demand in <select id="scope"></select></label><span id="stats" aria-live="polite"></span></div>
<div class="grid"><section><h2>The Bronx accounted for 38% of citywide requests</h2><p>All five boroughs remain visible for comparison.</p><img id="b" alt="Borough totals for January. Bronx 25,341, Brooklyn 16,794, Manhattan 15,538, Queens 8,927, Staten Island 629."></section><section><h2 id="dt"></h2><p>Each point counts reports created on one calendar day.</p><img id="d"></section><section><h2 id="ht"></h2><p>Reports pooled by hour across all 31 days.</p><img id="h"></section><section class="summary"><h2>What to do with the pattern</h2><p>Review intake coverage on January 21–22 and compare the report surge with queue lengths, scheduled coverage and handling times. Use the borough selector to see whether a local peak matched the citywide pattern.</p><p>One request represents one report. Multiple reports can concern the same building or problem. Borough counts describe intake workload. Housing stock, weather and staffing would be needed to explain differences or estimate resources.</p></section></div>
<footer>Source: <a href="https://data.cityofnewyork.us/d/erm2-nwe9">NYC Open Data, 311 Service Requests from 2020 to Present</a>. Problem: HEAT/HOT WATER. Created January 1–31, 2025.</footer>
<script>const views=VIEWS;const get=id=>document.getElementById(id);for(const key of Object.keys(views)){get('scope').add(new Option(key,key))}function draw(){const name=get('scope').value,v=views[name];get('stats').textContent=name+' · '+v.total+' requests · median '+v.median+' per day';for(const [id,i] of [['b',0],['d',1],['h',2]])get(id).src=v.charts[i];get('dt').textContent=v.daily;get('ht').textContent=v.hourly;get('d').alt=name+': '+v.daily;get('h').alt=name+': '+v.hourly}get('scope').onchange=draw;draw()</script></html>"""
Path("dashboard.html").write_text(html.replace("VIEWS",json.dumps(views)))
print(counts, daily.sum(axis=1).describe(), hourly.sum(axis=1).idxmax())
