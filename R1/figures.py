from summary import *
import shutil
from pathlib import Path
import pandas as pd,numpy as np
b=Path('..')
p=pd.read_csv(b/'04_분석/PERIO/panel_PERIO_std3.csv')
a=pd.read_csv(b/'02_패널/PERIO_national_agerates_std2.csv').query("profile=='all'")
w=a.query("year==2015").set_index('age').denom_nat
w=w/w.sum()
rates={y:1e5*(g.set_index('age').rate*w).sum()*p.loc[p.year==y,'cases'].sum()/g.patients_sum.sum() for y,g in a.groupby('year')}
B=b/'04_분석/PERIO';RS=r;SHP=b/'data/boundary/final.shp';FIG=OUTF='figs';Path(FIG).mkdir(exist_ok=True)
shutil.copyfile(B/'results_std3/S11_ehsa.csv',r/'S11_ehsa.csv')
s=pd.read_csv(r/'S6_spatial_RR.csv');print(s['class'].value_counts())
w=[]
for n in ['W1','W2','W3']:
 z=pd.read_csv(r/(n+'_map.csv'));assert z.region.tolist()==s.fbd_region.tolist()
 w.append(s.assign(**{'class':np.where(z.prob>.95,'hotspot',np.where(z.prob<.05,'coldspot','neutral'))},RR=z.RR))
q=pd.concat(w);q.to_csv(r/'S4b_window_spatialRR.csv',index=False)
counts=q.groupby(['class','sigungu_cd']).size().eq(3).groupby(level=0).sum();print(counts)
N=dict(asr=rates,hot_all_windows=counts.hotspot,main=est('main').rename(columns={'rr':'IRR'}).to_dict('index'),bw={i:tuple(a) for i,a in est('edu14').iterrows()},s43={('KH_type'+n[2:],i):tuple(a) for n in ['KHI','KHII','KHIV'] for i,a in est(n).iterrows()},nco={(n,i):tuple(a) for n in ['GCA','INFECT'] for i,a in est(n).iterrows()})

import os
def ci_tab():
    import pandas as pd, numpy as np
    a=pd.read_csv(os.path.join(os.path.dirname(os.path.dirname(B)),"02_패널","PERIO_national_agerates_std2.csv")).query("profile=='all'")
    w=a.query("year==2015").set_index("age").denom_nat; w=w/w.sum(); P=pd.read_csv(os.path.join(B,"panel_PERIO_std3.csv")); y=P.groupby("year")[["cases","offset"]].sum(); rows=[]
    for yr,g in a.groupby("year"):
        g=g.set_index("age"); k=y.cases[yr]/g.patients_sum.sum(); asr=1e5*(g.rate*w).sum()*k; se=1e5*k*np.sqrt((w**2*g.patients_sum/g.denom_nat**2).sum())
        cr=1e5*y.cases[yr]/y.offset[yr]; sc=1e5*np.sqrt(y.cases[yr])/y.offset[yr]; rows.append((yr,cr,cr-1.96*sc,cr+1.96*sc,asr,asr-1.96*se,asr+1.96*se))
    return pd.DataFrame(rows,columns="year cr cl cu asr al au".split()).set_index("year",drop=False)
def apc(s):
    import numpy as np, statsmodels.api as sm
    m=sm.OLS(np.log(s.values),sm.add_constant(s.index.values-2011.0)).fit(); b=m.params[1]; lo,hi=m.conf_int()[1]; f=lambda x:100*(np.exp(x)-1)
    return "%.1f%% (95%% CI %.1f-%.1f)"%(f(b),f(lo),f(hi))

import os, unicodedata, numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from PIL import Image
MM = 1 / 25.4; W = 170 * MM; DPI = 1000; LW = 0.3
plt.rcParams.update({"font.family": "Arial", "font.size": 8, "legend.fontsize": 8, "legend.title_fontsize": 8, "axes.linewidth": 0.5, "pdf.fonttype": 42})
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
G = gpd.read_file(SHP); G["region"] = G.region.map(NFC); G["cd"] = G.sigungu_cd.astype(str); G["sido"] = G.sigungu_cd.astype(str).str[:2]; SIDO = G.dissolve("sido")   # 결합은 시군구 코드(cd)로만, 이름 결합 금지 규칙
XL = (G.total_bounds[0], G.total_bounds[2]); YL = (G.total_bounds[1], G.total_bounds[3])
rd = lambda f: pd.read_csv(os.path.join(RS, f), encoding="utf-8-sig", dtype={"sigungu_cd": str})
def letter(ax, ch):   # 지도 축은 왼쪽 위 안쪽, 그래프 축은 y축 눈금 바깥 왼쪽 위(눈금 글자와 겹치지 않게)
    if ax.get_xlabel(): ax.text(-0.24, 1.06, ch, transform=ax.transAxes, fontsize=48, fontweight="bold", va="bottom", ha="left")
    else: ax.text(0.0, 1.01, ch, transform=ax.transAxes, fontsize=48, fontweight="bold", va="bottom", ha="left")
def mapax(ax):
    SIDO.boundary.plot(ax=ax, color="#404040", linewidth=0.45); ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_axis_off(); ax.set_aspect("equal")
    x0, x1 = XL; y0, y1 = YL; W_ = x1 - x0; H_ = y1 - y0   # 방위표·축척(좌표 단위 m, Korea TM)
    bx, by = x0 + 0.62 * W_, y0 + 0.04 * H_
    ax.plot([bx, bx + 100000], [by, by], color="black", lw=1.2, solid_capstyle="butt"); ax.text(bx + 50000, by + 0.012 * H_, "100 km", ha="center", va="bottom", fontsize=7)
    ax.annotate("", xy=(x0 + 0.93 * W_, y0 + 0.99 * H_), xytext=(x0 + 0.93 * W_, y0 + 0.75 * H_), arrowprops=dict(arrowstyle="-|>,head_length=1.2,head_width=0.6", color="black", lw=2.4)); ax.text(x0 + 0.93 * W_, y0 + 0.72 * H_, "N", ha="center", va="top", fontsize=24, fontweight="bold")
def save(fig, k):
    p = os.path.join(FIG, f"Fig{k}.png"); fig.savefig(p, dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=0.02); plt.close(fig)
    im = Image.open(p).convert("RGB"); im.save(p, dpi=(DPI, DPI)); im.save(os.path.join(OUTF, f"Figure{k}.tif"), dpi=(DPI, DPI), compression="tiff_lzw")
    return im.size

# Fig 1
S6 = rd("S6_spatial_RR.csv"); S6["fbd_region"] = S6.fbd_region.map(NFC); assert len(S6) == 229
BR = [0, 0.8, 0.9, 0.95, 1, 1.05, 1.1, 1.2, 99]; LB = ["<0.80", "0.80-0.89", "0.90-0.94", "0.95-0.99", "1.00-1.04", "1.05-1.09", "1.10-1.19", "≥1.20"]
PAL = ["#2166AC", "#4393C3", "#92C5DE", "#D1E5F0", "#FDDBC7", "#F4A582", "#D6604D", "#B2182B"]
fig = plt.figure(figsize=(W, 3.9)); a0 = fig.add_axes([0.0, 0.17, 0.50, 0.80]); a1 = fig.add_axes([0.62, 0.30, 0.36, 0.60])
d = S6.set_index("sigungu_cd"); gg = G.copy(); gg["v"] = gg.cd.map(d.RR); gg["c"] = gg.cd.map(d["class"]); assert gg.v.notna().all()
gg.plot(ax=a0, column="v", cmap=ListedColormap(PAL), norm=BoundaryNorm(BR, len(PAL)), edgecolor="#a0a0a0", linewidth=LW); mapax(a0)
gg[gg.c == "coldspot"].boundary.plot(ax=a0, color="#2171B5", linewidth=0.6, linestyle=(0, (2.0, 1.2))); gg[gg.c == "hotspot"].boundary.plot(ax=a0, color="black", linewidth=0.6); letter(a0, "A")
h = [Patch(facecolor=c, edgecolor="#777777", linewidth=LW, label=l) for c, l in zip(PAL, LB)] + [Patch(facecolor="none", edgecolor="black", linewidth=0.8, label="Hot spot"), Patch(facecolor="none", edgecolor="#2171B5", linewidth=0.8, linestyle="--", label="Cold spot")]
a0.legend(handles=h, title="Residual spatial RR", loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False, columnspacing=0.8, handlelength=1.3)
yrs = sorted(N["asr"]); P = pd.read_csv(os.path.join(B, "panel_PERIO_std3.csv")); y = P.groupby("year")[["cases", "offset"]].sum(); cr = 1e5 * y.cases / y.offset
a1.axvspan(2019.5, 2024.5, color="#ececec", lw=0, zorder=0); CI=ci_tab()
a1.fill_between(yrs, CI.cl/1000, CI.cu/1000, color="#404040", alpha=0.25, lw=0); a1.errorbar(yrs, CI.cr/1000, yerr=[(CI.cr-CI.cl)/1000,(CI.cu-CI.cr)/1000], color="#404040", marker="o", ms=2.5, lw=0.9, capsize=1.2, elinewidth=0.6, label="Crude, APC "+apc(CI.cr))
assert np.allclose(CI.asr.values,[N["asr"][t] for t in yrs]); a1.fill_between(yrs, CI.al/1000, CI.au/1000, color="#b2182b", alpha=0.25, lw=0); a1.errorbar(yrs, CI.asr/1000, yerr=[(CI.asr-CI.al)/1000,(CI.au-CI.asr)/1000], color="#b2182b", marker="s", ms=2.5, lw=0.9, capsize=1.2, elinewidth=0.6, label="Age-standardized, APC "+apc(CI.asr))
a1.text(2022, 49.3, "COVID-19 period", ha="center", va="top", fontsize=7, color="#555555")
a1.set_xticks([2011, 2014, 2017, 2020, 2024]); a1.set_ylim(20, 50); a1.set_ylabel("Treated persons per 100,000 (thousands)"); a1.set_xlabel("Year")
a1.spines[["top", "right"]].set_visible(False); a1.legend(frameon=False, loc="lower right", fontsize=7); letter(a1, "B")
s1 = save(fig, 1)

# Fig 2
EH = rd("S11_ehsa.csv"); EH["fbd_region"] = EH.fbd_region.map(NFC)
CATS = [f"{a} {b}" for b in ("hot", "cold") for a in ("New", "Consecutive", "Intensifying", "Persistent", "Diminishing", "Sporadic", "Oscillating", "Historical")] + ["No pattern"]
EPAL = {"New hot": "#fdd0a2", "Consecutive hot": "#fdae6b", "Intensifying hot": "#a50f15", "Persistent hot": "#de2d26", "Diminishing hot": "#fc9272", "Sporadic hot": "#fee0d2", "Oscillating hot": "#d6a5c9", "Historical hot": "#bcbddc",
        "New cold": "#c6dbef", "Consecutive cold": "#9ecae1", "Intensifying cold": "#08519c", "Persistent cold": "#3182bd", "Diminishing cold": "#6baed6", "Sporadic cold": "#deebf7", "Oscillating cold": "#a1d99b", "Historical cold": "#c7e9c0", "No pattern": "#f7f7f7"}
WM = rd("S4b_window_spatialRR.csv"); WM["fbd_region"] = WM.fbd_region.map(NFC)
nh = WM[WM["class"] == "hotspot"].groupby("sigungu_cd").size(); nc = WM[WM["class"] == "coldspot"].groupby("sigungu_cd").size()
assert int((nh == 3).sum()) == N["hot_all_windows"]
fig, (a0, a1) = plt.subplots(1, 2, figsize=(W, 4.3)); fig.subplots_adjust(left=0.0, right=1.0, top=0.95, bottom=0.30, wspace=0.02)
gg = G.copy(); gg["c"] = gg.cd.map(EH.set_index("sigungu_cd").EHSA); assert gg.c.notna().all()
gg.plot(ax=a0, color=[EPAL[c] for c in gg.c], edgecolor="#a0a0a0", linewidth=LW); mapax(a0); letter(a0, "A")
cnt = EH.EHSA.value_counts(); pres = [c for c in CATS if c in cnt.index]
a0.legend(handles=[Patch(facecolor=EPAL[c], edgecolor="#777777", linewidth=LW, label=f"{c} ({cnt[c]})") for c in pres], title="Category (districts)", loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, columnspacing=0.8, handlelength=1.2)
hh = gg.cd.map(nh).fillna(0).astype(int); cc = gg.cd.map(nc).fillna(0).astype(int)
gg["k"] = np.where((hh > 0) & (cc > 0), 9, hh - cc)   # 9 = 창에 따라 핫·콜드 모두
KP = {-3: "#2166AC", -2: "#67A9CF", -1: "#D1E5F0", 0: "#f7f7f7", 1: "#FDDBC7", 2: "#EF8A62", 3: "#B2182B", 9: "#c2a5cf"}
KL = {-3: "Cold spot in 3 windows", -2: "Cold spot in 2", -1: "Cold spot in 1", 0: "Neither", 1: "Hot spot in 1", 2: "Hot spot in 2", 3: "Hot spot in 3 windows", 9: "Hot and cold in different windows"}
gg.plot(ax=a1, color=[KP[k] for k in gg.k], edgecolor="#a0a0a0", linewidth=LW); mapax(a1); letter(a1, "B")
kc = gg.k.value_counts()
a1.legend(handles=[Patch(facecolor=KP[k], edgecolor="#777777", linewidth=LW, label=f"{KL[k]} ({kc.get(k, 0)})") for k in (3, 2, 1, 0, -1, -2, -3, 9) if kc.get(k, 0)], title="Windows 2011-2015, 2016-2019, 2020-2024", loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, columnspacing=0.8, handlelength=1.2)
s2 = save(fig, "S1")

# Fig 2 (본문) — 부분집합 안정 7개 변수의 모형별 RR
LAB = {"tertiary_educated_share": "University education index", "dentists_per_100k": "Dentist density", "screening_uptake": "Health screening uptake", "current_smoking_rate": "Current smoking"}
ORD = ["tertiary_educated_share", "dentists_per_100k", "screening_uptake", "current_smoking_rate"]

MOD = [("Principal model", lambda v: (N["main"][v]["IRR"], N["main"][v]["lo"], N["main"][v]["hi"]), "#000000", "o"),
       ("Knorr-Held type I", lambda v: N["s43"][("KH_typeI", v)][:3], "#2166AC", "s"),
       ("Knorr-Held type II", lambda v: N["s43"][("KH_typeII", v)][:3], "#762A83", "X"),
       ("Knorr-Held type IV", lambda v: N["s43"][("KH_typeIV", v)][:3], "#B2182B", "D"),
       ("Within-district component", lambda v: N["bw"][v + "__within"][:3], "#1b7837", "v"),
       ("Between-district component", lambda v: N["bw"][v + "__between"][:3], "#E08214", "P"),
       ("Gastric cancer care (comparison outcome)", lambda v: N["nco"][("GCA", v)][:3], "#7f7f7f", "^"),
       ("Infectious disease care (comparison outcome)", lambda v: N["nco"][("INFECT", v)][:3], "#BF812D", "<")]
fig, ax = plt.subplots(figsize=(W, 4.2)); fig.subplots_adjust(left=0.22, right=0.98, top=0.98, bottom=0.27)
off = np.linspace(-0.36, 0.36, len(MOD))
for i, v in enumerate(ORD):
    for (lab, f, col, mk), o in zip(MOD, off):
        e, lo, hi = f(v); ax.plot([lo, hi], [i + o] * 2, color=col, lw=0.8); ax.plot(e, i + o, marker=mk, color=col, ms=3.2, mew=0, ls="none")
ax.axvline(1, color="#404040", lw=0.5, ls=":"); ax.set_yticks(range(len(ORD))); ax.set_yticklabels([LAB[v] for v in ORD]); ax.invert_yaxis()
xt = [0.96, 0.98, 1.00, 1.02, 1.04, 1.06]; ax.set_xticks(xt); ax.set_xticklabels([f"{x:.2f}" for x in xt]); ax.minorticks_off()
ax.set_xlabel("Rate ratio per 1 SD (95% credible interval)"); ax.spines[["top", "right"]].set_visible(False)
ax.legend(handles=[Line2D([0], [0], color=c, marker=m, lw=0.8, ms=3.2, mew=0, label=l) for l, _, c, m in MOD], loc="upper center", bbox_to_anchor=(0.38, -0.13), ncol=3, frameon=False)
s3 = save(fig, 2)
for k, s in zip((1, "S1", 2), (s1, s2, s3)): print(f"Fig{k}: {s[0]}x{s[1]} px = {s[0]/DPI*25.4:.0f} x {s[1]/DPI*25.4:.0f} mm")