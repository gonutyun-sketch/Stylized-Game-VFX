"""Build the handoff from camera-projected projectile tracks exported by Unity."""
import json, math, sys
from pathlib import Path
p=Path(sys.argv[1])
out=Path(sys.argv[2])
def ms(f):return round(f/60,6)
def xy(v):return [round(v['x'],5),round(v['y'],5)]
def screen(v):
    x,y=xy(v)
    return 0<=x<=1 and 0<=y<=1
def coords(s,p):
    x,y=xy(p)
    return dict(solo=xy(s),process_top=[x,round(y/2,5)],final_bottom=[x,round(.5+y/2,5)])
center=coords(dict(x=.5,y=.5),dict(x=.5,y=.5))
events=[]
def cue(uid,kind,start,stop,strength,position,feature,parent=None,**kwargs):
    stop=min(480,stop)
    assert 0<=start<stop<=480
    e=dict(id=uid,group=parent,type=kind,start_frame=start,end_frame_exclusive=stop,end_frame_inclusive=stop-1,
           start_seconds=ms(start),end_seconds=ms(stop),duration_frames=stop-start,duration_seconds=ms(stop-start),
           intensity=round(min(1,strength),3),screen_position=position,visual=feature)
    e.update(kwargs)
    events.append(e)
cue("WELL","barrier_formation",0,23,.71,center,"Open well gathers into a refractive shell.")
cue("LOCK","fragment_assembly",0,22,.82,center,"58 swept plates pivot and close around the iris. Eight crests seat at the rim.")
cue("RETURN","loop_join",458,480,.42,center,"The vanes reopen. Continue into WELL at frame 0 without padding.",wrap_to_frame=0)
traces=[json.loads(line) for line in p.read_text(encoding="utf8").splitlines()]
assert len(traces)==27
for i,tr in enumerate(traces):
    f=tr['frame'];a=f-tr['lead'];power=round(tr['power'],2);s=power/1.36
    pos=coords(tr['center'][-1],tr['panel'][-1])
    gid=f'H{i+1:02d}'
    def add(name,kind,start,stop,strength,desc,**more):
        cue(gid+'-'+name,kind,start,stop,strength,pos,desc,gid,**more)
    # Record the spawn and the center crossing separately, as off-screen motion has a visible trail.
    def enter(tag):return a+next(i for i,v in enumerate(tr[tag]) if screen(v))
    color=['rose-violet','violet','ice blue'][f%3]
    form='orb with spinning hoops' if power>=1.07 else 'ringed lance' if power>1 else 'woven bolt' if power>.64 else 'dart'
    add('IN','energy_approach',a,f,.68*s,color+' '+form+'. Position denotes target. The head enters later than the simulated launch.',
        first_head_in_frame_solo=enter('center'),first_head_in_frame_split=enter('panel'),
        trajectory=[dict(frame=a+j,**coords(solo,panel)) for j,(solo,panel) in enumerate(zip(tr['center'],tr['panel']))])
    add('HIT','impact',f,f+3,s,'Contact with '+color+' '+form+'. Flash and local dent.',simulation_power=power,local_xy=xy(tr['site']))
    add('BREAK','fracture_growth',f,f+9,s*.87,'Radial branching and torn seams extend from the contact.')
    add('WAVE','shockwave',f,f+36,s*.93,'Cyan double front traverses the curved surface and fades.')
    add('SHIFT','fragment_separation',f,f+15,s*.77,'The surrounding plates lift and twist on their own pivots.')
    add('SPRAY','impact_fragments',f,f+43,s*.7,'Tangential sparks and chips fan out. Individual lifetimes vary.')
    add('FLOW','energy_transfer',f+1,f+49,s*.74,'Six moving arcs carry energy across seams and draw back.')
    add('HEAL','spatial_repair',f+10,f+math.ceil(44+power*4),s*.56,'Raised plates return at staggered times and the fracture front retracts.')
    if power>.66:
        add('VIB','shield_vibration',f,f+30,s*.68,'Damped body response. Strong strikes also deflect the lens.')
    if power>=1:
        add('CAM','camera_recoil',f,f+14,s*.32,'Brief camera recoil follows the heavy contact.')
events.sort(key=lambda e:(e['start_frame'],e['id']))
for e in events:
    active=[z['id'] for z in events if z is not e and e['start_frame']<z['end_frame_exclusive'] and z['start_frame']<e['end_frame_exclusive']]
    e['overlap']=bool(active);e['overlap_ids']=active
record=dict(project='Dotmoss / Dimensional Shield',fps=60,duration_seconds=8,frame_count=480,
    timing='Zero-based. Half-open [start_frame, end_frame_exclusive). Seconds use exclusive end. HIT marks exact contact. Secondary windows describe principal motion and include tails. Events may extend beyond the visible plate. One track for all three cuts.',
    coordinates='Normalized [x,y] from top left of the full frame. Solo applies to both standalone videos. Split coordinates include the panel offset. Offscreen head positions may be outside 0..1. Reaction positions use their projected contact anchor. Intensity is relative visual strength.',
    events=events)
(out/'AUDIO_EVENT_TIMELINE.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
lines=['# DIMENSIONAL SHIELD · Dotmoss','', '## Shared cue sheet','',
'All three edits run at 60 fps, 480 frames, exactly 8 seconds. Use the same track once in each version. The upper and lower impacts represent the same hit. Frame 0 is the first image. Ranges are half-open. At 48 kHz each frame spans 800 samples. The last sample of a loop is 383999.','',
'Use HIT starts for the 27 contact transients. IN starts at launch. The head enters each crop at the separate frames in the table. A trail or rim light may appear earlier. The secondary rows mark the main visual envelopes. Their intensity is relative, on a 0–1 scale. Exact overlap IDs and per-frame approach coordinates are in the JSON.','',
'All positions use normalized x,y from the upper left. Positions on reactions show the contact anchor. The split x,y values already include the vertical offset. RETURN ends immediately before WELL.','',
'## Contact index','', '| Group | Launch | Head enters solo / split | Contact | Seconds | Power | Shape and hue |','|---|---:|---:|---:|---:|---:|---|']
for e in events:
    if e['type']!='energy_approach':continue
    lines.append(f"| {e['group']} | {e['start_frame']} | {e['first_head_in_frame_solo']} / {e['first_head_in_frame_split']} | {e['end_frame_exclusive']} | {e['end_seconds']:.4f} | {next(t['intensity'] for t in events if t['id']==e['group']+'-HIT'):.2f} | {e['visual'].split('.')[0]} |")
lines+=['','## Event windows','','| ID | Type | Frames [in, out) | Seconds [in, out) | Duration s | Intensity | Solo | Upper | Lower | Overlap count | Visual cue |','|---|---|---|---|---:|---:|---|---|---|---:|---|']
for e in events:
    loc=' | '.join(f'{x:.3f}, {y:.3f}' for x,y in e['screen_position'].values())
    lines.append(f"| {e['id']} | {e['type']} | {e['start_frame']}–{e['end_frame_exclusive']} | {e['start_seconds']:.4f}–{e['end_seconds']:.4f} | {e['duration_seconds']:.4f} | {e['intensity']:.2f} | {loc} | {len(e['overlap_ids'])} | {e['visual']} |")
(out/'AUDIO_EVENT_TIMELINE.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
assert len(set(e['id'] for e in events))==len(events)
print('events',len(events),'hits',len(traces),'last frame',events[-1]['end_frame_inclusive'])
