"""Read actual first-pass results; missing data do not count as passes."""
import json,sys
from pathlib import Path
def main():
 d=json.loads(Path(sys.argv[1]).read_text());shots=d["shots"]
 if len(shots)!=20 or len({s["shot_id"] for s in shots})!=20: raise ValueError("Expected 20 unique shots")
 reported=[s for s in shots if type(s["first_take_pass"]) is bool]
 for s in reported:
  if not s["method"] or not s["qc_evidence"] or type(s["attempts"]) is not int or s["attempts"]<1 or s["additional_cost_usd"]!=0:
   raise ValueError("Missing evidence, method, attempts, or zero cost for "+s["shot_id"])
  if s["first_take_pass"] and s["final_pass"] is False: raise ValueError("Contradictory pass status")
 methods={s["method"] for s in reported}
 if len(methods)>1: raise ValueError("One 20-shot tracker per workflow; do not pool methods")
 passed=sum(s["first_take_pass"] for s in reported);final=sum(s["final_pass"] is True for s in reported)
 print(f"First-pass: {passed}/{len(reported)} reviewed; {20-len(reported)} not reviewed. Final pass: {final}/20.")
 print("Target met" if len(reported)==20 and passed>=18 and final==20 else "Target not established")
if __name__=="__main__": main()
