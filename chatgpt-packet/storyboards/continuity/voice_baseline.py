#!/usr/bin/env python3
"""Verify original game audio assets, measure input loudness, export reference WAVs locally."""
import argparse,hashlib,json,subprocess
from pathlib import Path
SAMPLES={
"warren-hint-lemonade.mp3":("Warren","avocado_v2:vdc_22255","warren-hint-lemonade.mp3","96d272e114650b7d6b4b6e652d5015b300297675"),
"warren-intro.mp3":("Warren","avocado_v2:vdc_22255","audio/arcade/warren-intro.mp3","d1dca9be4960c06e4f6a3dab6309b04cea1b3d51"),
"carrey-mania1.mp3":("Carrey","avocado_v2:goofy_clown","carrey-mania1.mp3","42cd88a41c2a84b7f5ebdb63c992ef8675024d7c"),
"carrey-nervous1.mp3":("Carrey","avocado_v2:goofy_clown","carrey-nervous1.mp3","af0ea61c8d643960c36c251e88028cb0ea9c5417"),
"carrey-hype-reaction.mp3":("Carrey","avocado_v2:goofy_clown","audio/arcade/carrey-hype-reaction.mp3","01801efef4679fca4ff8205b6c3f4b33271b3d39")}
def run(*args): return subprocess.run(args,check=True,capture_output=True,text=True)
def main():
 p=argparse.ArgumentParser();p.add_argument("source",type=Path);p.add_argument("output",type=Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);results=[]
 for filename,(speaker,preset,repo_path,sha) in SAMPLES.items():
  source=a.source/filename
  if not source.exists(): source=a.source/repo_path
  b=source.read_bytes();actual=hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
  if actual!=sha: raise ValueError(f"Original voice hash mismatch: {source}")
  probe=json.loads(run("ffprobe","-v","error","-show_entries","format=duration:stream=sample_rate,channels","-of","json",str(source)).stdout)
  log=run("ffmpeg","-hide_banner","-nostats","-i",str(source),"-af","loudnorm=I=-16:TP=-1:LRA=11:print_format=json","-f","null","-").stderr
  meter=json.loads(log[log.rfind("{"):log.rfind("}")+1])
  wav=source.stem+"-reference.wav";run("ffmpeg","-v","error","-i",str(source),"-c:a","pcm_s24le","-ar","48000",str(a.output/wav))
  results.append(dict(id="GC-VOICE-"+source.stem,speaker=speaker,preset_from_existing_game_handoff=preset,repo="gibbs-capital/gibbs-capital.github.io",path=repo_path,git_blob_sha=sha,duration_s=float(probe["format"]["duration"]),sample_rate=int(probe["streams"][0]["sample_rate"]),channels=probe["streams"][0]["channels"],input_lufs=float(meter["input_i"]),input_true_peak_dbtp=float(meter["input_tp"]),input_lra=float(meter["input_lra"]),local_wav=wav,listening_qc="pending"))
 (a.output/"voice-baseline.json").write_text(json.dumps({"status":"source hashes and meters verified; no subjective listening approval; no new voice generated","samples":results},indent=2)+"\n")
 print("Verified and measured",len(results),"original voice samples")
if __name__=="__main__":main()
