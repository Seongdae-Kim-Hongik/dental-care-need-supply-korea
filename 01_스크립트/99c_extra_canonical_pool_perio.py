#!/usr/bin/env python3
# 99c — 치주질환 진료(PERIO, 치과 이용) 가설 풀 추가 열(2026-11-09). 결합 규칙(코드표, 이름 결합 금지, 군위군 37310 별칭)은 99c_clrd와 같다.
#  정본 통합자료(통합자료_261030/01_공변량_229x2011_2024.csv)
#   dentists_per100k       = 정본 dentists(이미 인구 1,000명당 비율; 강남 1.5, 전국 합 0.3-0.4) × 100 — 치과 공급(가능 요인). 0값(무너진 칸)은 결측 → 시군구 안 선형 보간
#   basic_livelihood_rate  = 국민기초생활보장 수급자 비율(%) — 박탈(가능 요인). 2021-23 일반구 시 붕괴 칸 정정(아래)
#   tertiary_educated_share= 대졸 이상 비율(%) — 교육(소인 요인)
#  산출: 02_패널/EXT_canonical_pool_PERIO_261109.csv
import os, unicodedata
import numpy as np, pandas as pd
NFC = lambda s: unicodedata.normalize("NFC", str(s))
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, ".."))
ZD = os.environ.get("ST_CANON", os.path.join(os.path.expandvars("$ST_DATA_ROOT"), "기타/R_Studio/FBD_DATA_ZIP/통합자료_261030"))
PAN = os.path.join(ROOT, "02_패널")
C = pd.read_csv(os.path.join(ZD, "01_공변량_229x2011_2024.csv"), encoding="utf-8-sig", dtype={"sigungu_cd": str})
K = pd.read_csv(os.path.join(ZD, "00_시군구_229_대응표.csv"), encoding="utf-8-sig", dtype={"sigungu_cd": str}); assert K.sigungu_cd.is_unique and len(K) == 229
K.loc[K.sigungu_cd == "37310", "region"] = "대구시군위군"
C = C.drop(columns=["region"]).merge(K[["sigungu_cd", "region"]], on="sigungu_cd", how="left", validate="many_to_one"); assert C.region.notna().all()
out = pd.DataFrame({"year": C.year, "fbd_region": C.region.map(NFC),
                    "dentists_per100k": C.dentists.astype(float) * 100,
                    "basic_livelihood_rate": C.basic_livelihood_recipient_rate.astype(float),
                    "tertiary_educated_share": C.tertiary_educated_share.astype(float)})
out = out[(out.year >= 2011) & (out.year <= 2024)].sort_values(["fbd_region", "year"]).copy()
# 수급률 2021-23 일반구 시 붕괴 정정: 2020·2024 평균의 20% 미만 → 결측 → 시군구 안 선형 보간
ref = out[out.year.isin([2020, 2024])].groupby("fbd_region").basic_livelihood_rate.mean()
bad = out.year.isin([2021, 2022, 2023]) & (out.basic_livelihood_rate < 0.2 * out.fbd_region.map(ref))
print("[99c-perio] 수급률 결함 칸", int(bad.sum()), sorted(out.loc[bad, "fbd_region"].unique()))
assert 30 <= bad.sum() <= 40 and NFC("경상남도창원시") in set(out.loc[bad, "fbd_region"])
out.loc[bad, "basic_livelihood_rate"] = np.nan
z = out.dentists_per100k <= 0; print("[99c-perio] 치과의사 0값 칸", int(z.sum()), sorted(out.loc[z, "fbd_region"] + "_" + out.loc[z, "year"].astype(str))); out.loc[z, "dentists_per100k"] = np.nan
# 데이터 게이트 항목: 이웃 연도 평균 대비 20% 미만·5배 초과 칸 세기(정정 후)
for c in ["dentists_per100k", "basic_livelihood_rate", "tertiary_educated_share"]:
    out[c] = out.groupby("fbd_region")[c].transform(lambda s: s.interpolate(method="linear", limit_area="inside"))
    out[c] = out[c].fillna(out.groupby("fbd_region")[c].transform("mean"))
    nb = out.groupby("fbd_region")[c].transform(lambda s: (s.shift(1) + s.shift(-1)) / 2)
    lo = (out[c] < 0.2 * nb).sum(); hi = (out[c] > 5 * nb).sum()
    print(f"[99c-perio] 게이트 {c}: 이웃 평균 20% 미만 {int(lo)}칸, 5배 초과 {int(hi)}칸, 0값 {int((out[c] == 0).sum())}칸")
assert out.groupby("fbd_region").year.nunique().eq(14).all() and out.fbd_region.nunique() == 229 and not out.duplicated(["year", "fbd_region"]).any()
assert out.notna().all().all(), out.isna().sum()
fp = os.path.join(PAN, "EXT_canonical_pool_PERIO_261109.csv"); out.to_csv(fp, index=False, encoding="utf-8-sig")
print(f"[99c-perio] 저장 {fp} {out.shape}")
print(out.describe().T[["min", "50%", "max"]].round(2))
