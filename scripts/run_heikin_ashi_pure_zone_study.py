#!/usr/bin/env python3
"""Exploratory XAUUSD M5 Heikin Ashi Pure zone study; never reads the final holdout into calculations."""
import argparse, csv, json, math, statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def favorable_target(entry, direction, risk, multiple):
    if direction not in (-1, 1) or risk <= 0 or multiple <= 0:
        raise ValueError("direction must be +/-1 and risk/multiple positive")
    return entry + direction * risk * multiple


def load_development(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append((r["timestamp"], float(r["open"]), float(r["high"]),
                         float(r["low"]), float(r["close"]), float(r.get("volume") or 0)))
    cut = int(len(rows) * 0.8)
    if cut < 100:
        raise ValueError("Insufficient source history")
    # Only the first chronological 80% is returned to the research calculation.
    return rows[:cut], len(rows), rows[cut][0], rows[-1][0]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--csv", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--max-horizon", type=int, default=48)
    p.add_argument("--departure-atr", type=float, default=0.5)
    p.add_argument("--stop-buffer-atr", type=float, default=0.1)
    a = p.parse_args()
    rows, total, holdout_start, source_end = load_development(a.csv)
    n = len(rows)
    ts=[r[0] for r in rows]; o=[r[1] for r in rows]; h=[r[2] for r in rows]
    lo=[r[3] for r in rows]; c=[r[4] for r in rows]; vol=[r[5] for r in rows]

    # Standard Heikin Ashi, computed only from completed OHLC bars.
    hao=[0.0]*n; hac=[0.0]*n; pure=[0]*n; wick=[0.0]*n
    for i in range(n):
        hac[i]=(o[i]+h[i]+lo[i]+c[i])/4
        hao[i]=(o[i]+c[i])/2 if i==0 else (hao[i-1]+hac[i-1])/2
        if hac[i] < hao[i]:
            wick[i]=max(0.0,h[i]-max(hao[i],hac[i]))
            if wick[i] <= 1e-9: pure[i]=-1
        elif hac[i] > hao[i]:
            wick[i]=max(0.0,min(hao[i],hac[i])-lo[i])
            if wick[i] <= 1e-9: pure[i]=1

    tr=[0.0]*n; atr=[None]*n
    for i in range(n):
        tr[i]=h[i]-lo[i] if i==0 else max(h[i]-lo[i],abs(h[i]-c[i-1]),abs(lo[i]-c[i-1]))
        if i>=13: atr[i]=sum(tr[i-13:i+1])/14

    sma20=[None]*n; sma50=[None]*n; vmean=[None]*n; prior_hi=[None]*n; prior_lo=[None]*n
    s20=s50=sv=0.0
    for i in range(n):
        s20+=c[i]; sv+=vol[i]
        if i>=20: s20-=c[i-20]; sv-=vol[i-20]
        if i>=19: sma20[i]=s20/20; vmean[i]=sv/20
        s50+=c[i]
        if i>=50: s50-=c[i-50]
        if i>=49: sma50[i]=s50/50
        if i>=20: prior_hi[i]=max(h[i-20:i]); prior_lo[i]=min(lo[i-20:i])

    events=[]
    # Each pure run contributes its first candle as origin; evaluate 1- and 2-candle zones.
    for i in range(50,n-a.max_horizon-2):
        d=pure[i]
        if not d or (i>0 and pure[i-1]==d) or not atr[i] or atr[i]<=0: continue
        run=1
        while i+run<n and pure[i+run]==d and run<5: run+=1
        for width in (1,2):
            if width==2 and run<2: continue
            zi=i+width-1
            zlo=min(min(o[k],c[k]) for k in range(i,zi+1))
            zhi=max(max(o[k],c[k]) for k in range(i,zi+1))
            av=atr[zi]
            if zhi<=zlo or not av: continue
            # First depart in the expected direction by 0.5 ATR, then first return touch.
            depart=None
            for j in range(zi+1,min(n-a.max_horizon,zi+301)):
                if (d==-1 and lo[j]<=zlo-a.departure_atr*av) or (d==1 and h[j]>=zhi+a.departure_atr*av):
                    depart=j; break
            if depart is None: continue
            ret=None
            for j in range(depart+1,min(n-a.max_horizon,depart+301)):
                if lo[j]<=zhi and h[j]>=zlo: ret=j; break
            if ret is None: continue

            # Entry at first boundary met on return; stop beyond far boundary.
            entry=zlo if d==-1 else zhi
            stop=zhi+a.stop_buffer_atr*av if d==-1 else zlo-a.stop_buffer_atr*av
            risk=abs(entry-stop)
            if risk<=0: continue
            multiples=(0.5,1.0,1.5,2.0)
            outcomes={str(x):"unresolved" for x in multiples}
            exits={str(x):None for x in multiples}
            mfe=mae=0.0
            for k in range(ret,min(n,ret+a.max_horizon)):
                fav=(entry-lo[k]) if d==-1 else (h[k]-entry)
                adv=(h[k]-entry) if d==-1 else (entry-lo[k])
                mfe=max(mfe,fav); mae=max(mae,adv)
                hit_stop=h[k]>=stop if d==-1 else lo[k]<=stop
                for mult in multiples:
                    key=str(mult)
                    if outcomes[key]!="unresolved": continue
                    target=favorable_target(entry,d,risk,mult)
                    hit_target=lo[k]<=target if d==-1 else h[k]>=target
                    if hit_stop: outcomes[key]="failure"; exits[key]=k
                    elif hit_target: outcomes[key]="success"; exits[key]=k
                if all(v!="unresolved" for v in outcomes.values()): break
            dt=datetime.fromisoformat(ts[zi].replace("Z","+00:00"))
            events.append({
                "zone_id":f"{width}-{i}","zone_width":width,"direction":"sell" if d==-1 else "buy",
                "created_at":ts[zi],"retest_at":ts[ret],"exit_at":ts[exits["1.0"]] if exits["1.0"] is not None else "",
                "zone_low":zlo,"zone_high":zhi,"zone_width_price":zhi-zlo,"atr14":av,"zone_atr_width":(zhi-zlo)/av,
                "pure_run_length":run,"ha_body_ratio":abs(hac[i]-hao[i])/max(h[i]-lo[i],1e-12),
                "wick_price":wick[i],
                "trend_sma20_50":"up" if sma20[i] and sma50[i] and sma20[i]>sma50[i] else "down" if sma20[i] and sma50[i] and sma20[i]<sma50[i] else "unknown",
                "close_vs_sma20":"above" if sma20[i] and c[i]>sma20[i] else "below" if sma20[i] else "unknown",
                "volume_vs_mean20":vol[i]/vmean[i] if vmean[i] and vmean[i]>0 else None,
                "dist_prior_high_atr":(prior_hi[i]-c[i])/av if prior_hi[i] is not None else None,
                "dist_prior_low_atr":(c[i]-prior_lo[i])/av if prior_lo[i] is not None else None,
                "utc_hour":dt.hour,"weekday":dt.weekday(),"retest_delay_bars":ret-zi,
                "penetration_atr":(max(0,zhi-lo[ret]) if d==-1 else max(0,h[ret]-zlo))/av,
                "mfe_r":mfe/risk,"mae_r":mae/risk,"outcome":outcomes["1.0"],
                **{f"outcome_{k}r":v for k,v in outcomes.items()}
            })

    # Reduce dense overlapping detections: one per direction/zone-size/12-bar origin bucket.
    chosen={}
    for e in events:
        ix=int(e["zone_id"].split("-")[1]); key=(e["direction"],e["zone_width"],ix//12)
        if key not in chosen or e["retest_delay_bars"]<chosen[key]["retest_delay_bars"]: chosen[key]=e
    sample=list(chosen.values())

    def summarize(items):
        wins=sum(x["outcome"]=="success" for x in items)
        losses=sum(x["outcome"]=="failure" for x in items)
        unresolved=sum(x["outcome"]=="unresolved" for x in items)
        resolved=wins+losses
        result={"zones":len(items),"success":wins,"failure":losses,"unresolved":unresolved,
                "resolved_success_rate_pct":100*wins/resolved if resolved else None}
        if resolved:
            q=wins/resolved; z=1.96; den=1+z*z/resolved
            center=(q+z*z/(2*resolved))/den
            half=z*math.sqrt(q*(1-q)/resolved+z*z/(4*resolved*resolved))/den
            result["success_rate_wilson_95ci_pct"]=[100*(center-half),100*(center+half)]
        else: result["success_rate_wilson_95ci_pct"]=None
        for mult in ("0.5","1.0","1.5","2.0"):
            vals=[x[f"outcome_{mult}r"] for x in items]
            w=sum(v=="success" for v in vals); l=sum(v=="failure" for v in vals); den=w+l
            rate=w/den if den else None
            result[f"target_{mult}r_success_pct"]=100*rate if rate is not None else None
            result[f"target_{mult}r_resolved_n"]=den
            result[f"target_{mult}r_gross_expectancy_R"]=rate*float(mult)-(1-rate) if rate is not None else None
        result["mean_mfe_r"]=statistics.mean(x["mfe_r"] for x in items) if items else None
        result["mean_mae_r"]=statistics.mean(x["mae_r"] for x in items) if items else None
        return result

    by_variant={}
    feature_groups={}
    for width in (1,2):
        for direction in ("buy","sell"):
            subset=[x for x in sample if x["zone_width"]==width and x["direction"]==direction]
            key=f"{width}_candle_{direction}"; by_variant[key]=summarize(subset)
            feature_groups[key]={}
            features=[
                ("trend_alignment",lambda x:"aligned" if (x["direction"]=="buy" and x["trend_sma20_50"]=="up") or (x["direction"]=="sell" and x["trend_sma20_50"]=="down") else "not_aligned"),
                ("volume_activity",lambda x:"high" if x["volume_vs_mean20"] is not None and x["volume_vs_mean20"]>=1.5 else "normal_or_low"),
                ("zone_width_atr",lambda x:"narrow" if x["zone_atr_width"]<0.5 else "wide"),
                ("pure_run",lambda x:"3plus" if x["pure_run_length"]>=3 else "1or2")
            ]
            for name,fn in features:
                feature_groups[key][name]={v:summarize([x for x in subset if fn(x)==v]) for v in sorted(set(fn(x) for x in subset))}

    out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    if sample:
        with open(out/"ha_pure_zone_events.csv","w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(sample[0].keys())); w.writeheader(); w.writerows(sample)
    report={
        "status":"DEVELOPMENT_ONLY_EXPLORATORY_EVENT_STUDY","instrument":"XAUUSD",
        "source":"Dukascopy historical bid OHLCV","timeframe":"M5","timezone":"UTC",
        "data":{"source_bars_total":total,"development_bars_used":n,"development_start":ts[0],
                "development_end":ts[-1],"holdout_start_not_used":holdout_start,"full_source_end":source_end,
                "holdout_status":"RESERVED_NOT_EVALUATED"},
        "definitions":{"pure":"completed HA close below/above HA open and corresponding upper/lower wick <= 1e-9 price units",
                       "zone_variants":"real OHLC body of first Pure candle; union of first two consecutive same-direction Pure candle bodies",
                       "retest":"favorable departure >= 0.5 ATR, then first zone touch within 300 M5 bars",
                       "entry":"near zone edge (lower edge sell, upper edge buy)","stop":"far zone edge plus 0.1 ATR",
                       "target_grid_R":[0.5,1.0,1.5,2.0],"horizon_bars":a.max_horizon,
                       "same_bar_ambiguity":"conservative stop-first"},
        "counts":{"raw_events":len(events),"clustered_events":len(sample)},
        "overall":summarize(sample),"by_zone_width_direction":by_variant,
        "feature_groups_stratified_by_zone_width_and_direction":feature_groups,
        "limitations":["M5 XAUUSD only; no inference to other instruments/timeframes",
                       "Dukascopy bid OHLCV is not Exness execution data",
                       "tick volume is an activity proxy, not centralized traded volume or order-book depth",
                       "entry/stop/target rules are explicit research operationalizations, not confirmed user execution rules",
                       "overlap clustering is one event per direction/zone width/12-bar origin bucket",
                       "expectancy is gross before all trading costs; no broker cost model",
                       "Wilson intervals are naive binomial intervals and do not correct for serial dependence",
                       "feature differences are descriptive, not causal or validated predictive evidence",
                       "final 20% holdout was not used"]}
    (out/"ha_pure_zone_report.json").write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8")
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
