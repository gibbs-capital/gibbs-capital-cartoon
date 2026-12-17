"""Run in Blender background. Creates PREVIS ONLY, not final character models or release footage.
blender -b --python build_layout_blender.py -- PLATES_DIR OUTPUT.blend
"""
import bpy, sys, json, math
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
if len(args)!=2:raise SystemExit("Expected reference crop directory and output .blend")
plates,out=map(Path,args)
if out.exists(): raise FileExistsError(out)
cal=json.loads(Path(__file__).with_name("reference_calibration.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name="GIBBS_GATE7_PREVIS_NOT_FINAL"
scene["approval"]="UNAPPROVED PREVIS ONLY — NOT NEW CHARACTER ART, NOT FOR RELEASE"
scene["scale_warning"]="Carrey height=1 staging unit; Warren height=1.4, gate width=3.0 are provisional staging choices, NOT measured mutual 3D scale; confirm on approved footage."
scene.render.fps=24;scene.frame_start=1;scene.frame_end=720
scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=50
for f,n in [(1,'S010 setup'),(121,'S020 risky choice'),(241,'S030 trouble'),(361,'S040 safety net'),(481,'S050 value example'),(601,'S060 seventh lock')]:scene.timeline_markers.new(n,frame=f)
def collection(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
refs=collection("01_LOCKED_REFERENCE_PLATES"); rigcol=collection("02_LAYOUT_RIGS_NOT_FINAL");gatecol=collection("03_GATE_PROXY_NOT_FINAL");setcol=collection("04_SET_LAYOUT_NOT_FINAL");cameracol=collection("05_CAMERA")
def move(obj,c):
 for x in list(obj.users_collection):x.objects.unlink(obj)
 c.objects.link(obj);return obj
def empty(name,c,loc):
 o=bpy.data.objects.new(name,None);c.objects.link(o);o.location=loc;return o
def material(name,rgb):
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);return m
wood=material("PREVIS wood",(.22,.09,.035)); brass=material("PREVIS brass",(.65,.38,.10)); ground=material("PREVIS path",(.34,.22,.10))
def cube(name,loc,dim,mat,c,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=move(bpy.context.object,c);o.name=name;o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
 if parent:o.parent=parent
 return o
def plank(name,a,b,thick,depth,mat,c,parent=None):
 a,b=Vector(a),Vector(b);o=cube(name,(a+b)/2,(thick,depth,(b-a).length),mat,c,parent)
 o.rotation_mode="QUATERNION";o.rotation_quaternion=(b-a).to_track_quat("Z","Y");return o
for key,x,scale in [("CARREY-v1",-2.0,1.0),("WARREN-v1",2.0,1.4)]:
 path=plates/(key+"-front.png")
 o=empty(key+" original plate",refs,(x,2,scale/2));o.empty_display_type="IMAGE";o.empty_display_size=scale
 o.data=bpy.data.images.load(str(path.resolve()));o.data.pack();o.rotation_euler=(math.pi/2,0,0);o.color=(1,1,1,.8);o.hide_render=True
 # Bones from manually marked front-sheet landmarks, with provisional unobserved joint positions.
 # Not a rigged character mesh; for blocking only.
 f=cal["characters"][key]["front"];H=f["floor"][1]-f["hair_top"][1];cx=f["floor"][0]
 def pos(pt):return ((pt[0]-cx)/H*scale,0,(f["floor"][1]-pt[1])/H*scale)
 arm=bpy.data.armatures.new(key+" layout skeleton");ob=bpy.data.objects.new(key+" PREVIS skeleton",arm);rigcol.objects.link(ob);ob.location=(x,-.4,0);ob.show_in_front=True
 ob["status"]="Previs skeleton without skinned surface; depth and joints provisional"
 bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode="EDIT")
 def bone(n,a,b,parent=None):
  j=arm.edit_bones.new(n);j.head=pos(a);j.tail=pos(b)
  if parent:j.parent=parent
  return j
 hip=f["hip_center"];neck=((f["shoulder_left"][0]+f["shoulder_right"][0])/2,f["shoulder_left"][1]);root=bone("root",[cx,f["floor"][1]],hip);sp=bone("spine",hip,neck,root);bone("head",neck,f["hair_top"],sp)
 for side in ("left","right"):
  s=f["shoulder_"+side];k=f["knee_"+side];a=f["ankle_"+side]
  sign=-1 if side=="left" else 1;el=[s[0]+sign*10,(s[1]+hip[1])/2];hand=[el[0]+sign*5,hip[1]+10]
  u=bone("upper_arm_"+side,s,el,sp);bone("forearm_"+side,el,hand,u);leg=bone("thigh_"+side,[hip[0]+sign*8,hip[1]],k,root);bone("shin_"+side,k,a,leg)
 bpy.ops.object.mode_set(mode="OBJECT");ob.select_set(False)
# Gate ratio is measured in image plane, not surveyed 3D. Width 3 units only to stage action.
g=cal["gate"];x0,y0,x1,y1=g["closed_gate_bounds"];w=3;h=w*(y1-y0)/(x1-x0);bottom=.18
# Center origin keeps unknown hinge/opening direction uncommitted.
leaf=empty("GATE_LEAF_PROXY_hinge_unknown",gatecol,(0,0,0));leaf["calibration"]="Image-plane proportions; hinge side not approved."
for z,label in [(bottom,"bottom"),(bottom+h/2,"mid"),(bottom+h,"top")]:cube("gate_rail_"+label,(0,0,z),(w,.08,.075),wood,gatecol,leaf)
for x,label in [(-w/2,"left"),(0,"center"),(w/2,"right")]:cube("gate_stile_"+label,(x,0,bottom+h/2),(.09,.10,h),wood,gatecol,leaf)
for a,b,n in [((-w/2,0,bottom),(0,0,bottom+h),"left_brace"),((0,0,bottom),(w/2,0,bottom+h),"right_brace")]:plank(n,a,b,.07,.07,wood,gatecol,leaf)
for x,label in [(-w/2-.25,"left"),(w/2+.25,"right")]:cube("post_"+label,(x,0,.65),(.22,.23,1.3),wood,gatecol)
for i,(px,py) in enumerate(g["lock_centers_left_to_right"],1):
 x=(px-x0)/(x1-x0)*w-w/2; z=bottom+(y1-py)/(y1-y0)*h;state=empty("LOCK_%02d_STATE"%i,gatecol,(x,-.085,z));state.parent=leaf;state["prop_id"]="LOCK-%02d"%i;state["story_state"]="UNKNOWN — set from approved prior shot";state["opened"]=False
 cube("LOCK_%02d_body_proxy"%i,(0,0,0),(.19,.07,.18),brass,gatecol,state)
 bpy.ops.mesh.primitive_torus_add(major_radius=.067,minor_radius=.012,location=(0,0,.105),rotation=(math.pi/2,0,0));o=move(bpy.context.object,gatecol);o.name="LOCK_%02d_shackle_proxy"%i;o.parent=state;o.data.materials.append(brass)
cube("ground_proxy",(0,0,-.07),(18,18,.1),ground,setcol)
for name,loc in [("barn_screen_left_proxy",(-3,5,.5)),("farmhouse_screen_right_proxy",(3,5,.5)),("tree_left_proxy",(-6,2,.5)),("corn_right_proxy",(6,2,.5))]:
 o=empty(name,setcol,loc);o["note"]="Only approximate staging from source image, no world coordinate measured"
env=empty("FARM-GATE-v1 full reference",refs,(0,5,2));env.empty_display_type="IMAGE";env.empty_display_size=5;env.data=bpy.data.images.load(str((plates/"FARM-GATE-v1-full.png").resolve()));env.data.pack();env.rotation_euler=(math.pi/2,0,0);env.hide_render=True
bpy.ops.object.camera_add(location=(0,-6,2.1));cam=move(bpy.context.object,cameracol);cam.name="PREVIS 35mm";cam.rotation_euler=(Vector((0,0,.7))-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.lens=35;scene.camera=cam
# No animation/rigged meshes claimed. Save local file; do not publish.
out.parent.mkdir(parents=True,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()))
assert len([o for o in gatecol.objects if o.get("prop_id")])==7
print("PREVIS OK: two skeletons, three packed original reference plates, exactly seven individually tracked locks.")
