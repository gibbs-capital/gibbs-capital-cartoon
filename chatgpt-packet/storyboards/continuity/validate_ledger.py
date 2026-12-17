#!/usr/bin/env python3
"""Metadata gate only; never claims to assess rendered video or sound."""
import json, sys
from pathlib import Path
CHECKS = ("identity","proportions","wardrobe","props","geography","camera_light","action_endpoint","voice","clean_audio","lesson")
STATE = ("character","proportions","wardrobe","props","geography","lighting","action","screen_direction")
VOICES = {"Warren":"avocado_v2:vdc_22255","Carrey":"avocado_v2:goofy_clown"}
def present(value):
    return value is not None and value != "" and value != [] and value != {}
def filled(value):
    if isinstance(value, dict): return bool(value) and all(filled(v) for v in value.values())
    if isinstance(value, list): return bool(value) and all(filled(v) for v in value)
    return present(value)
def main():
    if len(sys.argv) != 2:
        print("Usage: python validate_ledger.py <episode-ledger.json>")
        return 2
    data = json.loads(Path(sys.argv[1]).read_text())
    shots = data["shots"]; errors=[]; seen={}; first=[]; total=passed=reviewed=0
    for s in shots:
        key=f'{s["id"]}@{s["revision"]}'
        def require(ok, msg):
            if not ok: errors.append(f"{key}: {msg}")
        require(key not in seen, "duplicate shot revision")
        accepted=s["status"]=="approved"
        r=s.get("review",{}); checks=r.get("checks",{})
        if s.get("revision")==1 and isinstance(r.get("first_pass"),bool): first.append(r["first_pass"])
        for c in CHECKS:
            q=checks.get(c,{}); result=q.get("result")
            if result=="na" and present(q.get("evidence")):
                if accepted and c in ("identity","proportions","props","geography","action_endpoint","clean_audio","lesson"):
                    require(False,f"critical check {c} cannot be N/A")
                continue
            total+=1
            if result in ("pass","fail") and present(q.get("evidence")): reviewed+=1
            if result=="pass" and present(q.get("evidence")): passed+=1
            if accepted:
                require(result in ("pass","na") and present(q.get("evidence")),f"QC {c} lacks pass or justified N/A")
                if c in ("identity","proportions","props","geography","action_endpoint","lesson"):
                    require(result=="pass",f"critical visual/story check {c} cannot be N/A")
        for line in s.get("audio",{}).get("dialogue",[]):
            if line.get("speaker") in VOICES:
                require(line.get("voice_preset")==VOICES[line["speaker"]],"wrong original voice preset")
            if accepted:
                require(present(line.get("take_id")) and present(line.get("voice_reference_id")) and present(line.get("line")),"dialogue provenance missing")
                require(checks.get("voice",{}).get("result")=="pass","spoken dialogue must pass voice QC")
                for k in ("delivery","start_end_time","pronunciation_notes","lip_sync_evidence"):
                    require(present(line.get(k)),f"dialogue {k} missing")
        if accepted:
            for c in ("reviewer","date","contact_sheet_id"): require(present(r.get(c)),f"missing review {c}")
            require(isinstance(r.get("first_pass"),bool),"first-pass outcome missing")
            require(present(s.get("calibration_report_id")),"approved calibration report required")
            require(not str(s.get("calibration_report_id")).startswith("GC-CAL-20261216-REFS-v1"),"provisional reference calibration alone is not an approval")
            for f in ("first","middle","last"): require(present(s.get("frames",{}).get(f)),f"missing {f} frame")
            for k in ("model","prompt_id","settings","clip_id"): require(present(s.get("source",{}).get(k)),f"source {k} missing")
            for k in ("size","angle","lens","movement","axis"): require(present(s.get("camera",{}).get(k)),f"camera {k} missing")
            for k in ("cause","consequence","explanation","payoff"): require(present(s.get("lesson",{}).get(k)),f"lesson {k} missing")
            for k in ("music_cue","sfx_cue","room_tone","mix_report_id"): require(present(s.get("audio",{}).get(k)),f"audio {k} missing (write explicit none if applicable)")
            require(checks.get("clean_audio",{}).get("result")=="pass","clean audio QC required")
            if s.get("audio",{}).get("dialogue"):
                require(present(s["audio"].get("clean_dialogue_stem_id")),"clean dialogue stem required")
            require(present(s.get("start_reference_id")),"missing start reference")
            require("STYLE-PROOF-v1" in s.get("refs",[]),"canonical style reference missing")
            require(any(a in s.get("refs",[]) for a in ("CARREY-v1","WARREN-v1")),"canonical character reference missing")
            for k in STATE:
                for side in ("state_in","state_out"): require(filled(s.get(side,{}).get(k)),f"{side}.{k} details missing")
            if s.get("cut_type")!="scene_start":
                p=seen.get(s.get("previous_approved_shot"))
                require(p is not None and p.get("status")=="approved","previous approved revision missing")
                if p:
                    for k in STATE:
                        require(p.get("state_out",{}).get(k)==s.get("state_in",{}).get(k),f"unmatched predecessor state: {k}; log changes as on-screen state transitions or approved cut in revised predecessor endpoint")
                    if s.get("cut_type")=="continuous":
                        require(p.get("frames",{}).get("last")==s.get("start_reference_id"),"continuous cut lacks prior approved endpoint")
        seen[key]=s
    print(f"Recorded checks: {passed}/{total} pass; {reviewed}/{total} reviewed (not visual verification)")
    print(f"Recorded first-pass yield: {sum(first)}/{len(first)}" if first else "First-pass yield: unmeasured")
    print(f"Approved shots: {sum(s['status']=='approved' for s in shots)}/{len(shots)}")
    for e in errors: print("ERROR:",e)
    if errors: return 1
    print("Metadata validation complete; draft shots are NOT approved.")
    return 0
if __name__=="__main__": raise SystemExit(main())

