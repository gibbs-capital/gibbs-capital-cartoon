#!/usr/bin/env python3
"""Reproduce local calibration crops and sample reference pixels, not new artwork."""
import argparse, json, hashlib
from pathlib import Path
from PIL import Image, ImageDraw
def gitsha(p):
    b=p.read_bytes()
    return hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
def main():
    p=argparse.ArgumentParser(); p.add_argument("reference_dir",type=Path);p.add_argument("output",type=Path); a=p.parse_args()
    data=json.loads(Path(__file__).with_name("reference_calibration.json").read_text())
    a.output.mkdir(parents=True,exist_ok=False)
    results={}
    for key,v in list(data["characters"].items())+[("FARM-GATE-v1",data["gate"])]:
        path=a.reference_dir/v["file"]
        if gitsha(path)!=v["git_blob_sha"]: raise ValueError("Reference hash mismatch: "+str(path))
        im=Image.open(path).convert("RGB"); iw,ih=im.size; w,h=data["source_preview_size"]
        preview=im.resize((w,h)); annotated=preview.copy(); draw=ImageDraw.Draw(annotated)
        for name,box in v["plates"].items():
            xy=tuple(round(c*(iw/w if i%2==0 else ih/h)) for i,c in enumerate(box))
            im.crop(xy).save(a.output/(key+"-"+name+".png"))
            draw.rectangle(box,outline="cyan",width=1);draw.text((box[0]+2,box[1]+2),name,fill="cyan",stroke_width=1,stroke_fill="black")
        sample={n:"#%02x%02x%02x"%preview.getpixel(tuple(xy)) for n,xy in v["colour_sample_points"].items()}
        measured={"source":v["file"],"source_git_sha":v["git_blob_sha"],"dimensions":[iw,ih],"approx_sample_srgb":sample}
        if "front" in v:
            f=v["front"];height=f["floor"][1]-f["hair_top"][1]
            measured["image_plane_ratios"]={"head_including_hair_height_over_standing_height":round((f["chin"][1]-f["hair_top"][1])/height,3),"eye_center_spacing_over_height":round((f["eye_right"][0]-f["eye_left"][0])/height,3),"hair_width_over_height":round((f["hair_right"][0]-f["hair_left"][0])/height,3),"shoulder_width_over_height":round((f["shoulder_right"][0]-f["shoulder_left"][0])/height,3),"hip_y_over_height_from_floor":round((f["floor"][1]-f["hip_center"][1])/height,3)}
            for name,xy in f.items():
                if isinstance(xy,list) and len(xy)==2 and all(isinstance(z,int) for z in xy): draw.ellipse((xy[0]-3,xy[1]-3,xy[0]+3,xy[1]+3),fill="yellow")
        else:
            x0,y0,x1,y1=v["closed_gate_bounds"];width=x1-x0
            measured["image_plane_ratios"]={"gate_leaf_height_over_width":round((y1-y0)/width,3),"lock_count":len(v["lock_centers_left_to_right"]),"lock_centers_x_relative_to_leaf_width":[round((x-x0)/width,3) for x,y in v["lock_centers_left_to_right"]]}
            for i,(x,y) in enumerate(v["lock_centers_left_to_right"],1):draw.text((x-4,y-11),str(i),fill="yellow",stroke_width=1,stroke_fill="black")
        annotated.save(a.output/(key+"-annotated.png"));results[key]=measured
    (a.output/"measurement-report.json").write_text(json.dumps(results,indent=2)+"\n")
    print("Generated",len(list(a.output.iterdir())),"files; original reference bytes unchanged.")
if __name__=="__main__": main()
