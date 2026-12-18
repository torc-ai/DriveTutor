"""curated_val variant of alpasim_frames.py (2026-12-11): dump (scene time s, frame file) for the base and texec arms of a
re-rendered scene (render10hz/<short>/<arm>/), on the same clock as the val100 grids (t=0 at the first metrics sample).
Rollout dirs are given on the command line instead of being looked up in the val100 tables.
Usage (alpasim-video venv): alpasim_frames_cv.py <short> <out.json> base=<rollout_dir> texec=<rollout_dir>"""
import csv, json, os, sys
from PIL import Image
sys.path.insert(0, '/mnt/efs/users/rod/cvpr_supp_demos/scripts')
import alpasim_val100_index as IX
from make_alpasim_students_grid import R10, metrics_t0

short, out = sys.argv[1], sys.argv[2]
dirs = dict(kv.split('=', 1) for kv in sys.argv[3:])
res = {}
for arm, rd in dirs.items():
    rd = rd.rstrip('/')
    d = os.path.join(R10, short, arm)
    fr = {int(r['frame_end_us']): os.path.join(d, r['file']) for r in csv.DictReader(open(os.path.join(d, 'frames.csv'))) if r['camera'] == 'f0'}
    m0 = metrics_t0(rd)
    o = IX.official(IX.read_metrics(os.path.join(rd, 'metrics.parquet')))
    ts = sorted(fr)
    res[arm] = dict(m0=m0, frames=[[(t - m0) / 1e6, fr[t]] for t in ts], reason=o['reason'] or None,
                    t_end=o['t_end'] if o['reason'] else None, cls=o['cls'], t_event=o['t_event'], score=o['score'],
                    rollout=rd, size=Image.open(fr[ts[0]]).size)
json.dump(res, open(out, 'w'))
for arm, r in res.items():
    print(arm, r['size'], len(r['frames']), round(r['frames'][0][0], 2), round(r['frames'][-1][0], 2), r['reason'], r['t_end'], r['cls'], r['t_event'], r['score'])
