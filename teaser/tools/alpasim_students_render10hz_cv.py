"""[curated_val variant, 2026-12-11: rollout dirs via --dir arm=path instead of the val100 table]
Re-render the front camera of several arms' Alpasim val100 rollouts of ONE scene at 10 Hz, from the logged rollout.asl
(no model calls, no simulator): agent alpasim_students, CVPR supp v2, 2026-11-23.

Why: the students (ReCogDrive base / fine-tunes) and the teacher log their camera at the 2 Hz decision rate; Alpamayo and
AutoVLA log 10 Hz but from a hooded 120 deg camera with Alpasim's overlays. For a fair, smooth grid every arm is
re-rendered here from the SAME camera(s) at 10 Hz with ONE renderer (same flags for every arm):
  - ego path at 10 Hz: the arm's logged controller requests replayed through Alpasim's controller with the arm's own
    controller-config.yaml (alpasim_rr_copy.ego_path, a frozen copy of distill/rerender.py); it reproduces every logged
    step end (check.json: controller_end_vs_logged_max_m);
  - traffic: the logged (replayed) actors, as the runtime builds them (alpasim_rr_copy.traffic);
  - cameras (--cams): `f0` = nuPlan CAM_F0 pinhole re-mount of the front wide camera (63 deg, no hood; the geometry the
    students' eval uses), `wide` = native 120 deg f-theta front wide, no hood.
Also writes bev.json per scene: vector-map polylines around the drive, actors per 10 Hz frame, the recorded human path.

Outputs (EFS): /mnt/efs/users/rod/cvpr_supp_demos/v2/work_alpasim_students/render10hz/<short>/<arm>/
  frames/<cam>/<frame_end_us>.jpg, frames.csv, ego_10hz.csv, check.json, actors.json ; <short>/bev_map.json
Usage (garage python, see alpasim_students_render10hz.sh):
  alpasim_students_render10hz.sh <short> --arms texec,base,alpamayo15,alpamayo2,autovla --gpu 4 --port 32150
"""
import argparse, asyncio, csv, glob, json, os, subprocess, sys, time, types
import numpy as np
import pandas as pd
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import alpasim_rr_copy as RR  # noqa: E402

TAB = os.path.join(HERE, '..', 'tables', 'alpasim_val100_all_agents.csv')
OUT = os.path.join(HERE, '..', 'v2', 'work_alpasim_students', 'render10hz')
NRE = '/opt/dlami/nvme/rod/datasets/alpasim/data/nre-artifacts'          # host dir mounted at /mnt/nre-data
LINKDIR = 'scenesets/_cvpr_alpasim_students'                             # cache-like symlinks (cheap, NVMe ok)
F0 = dict(rig_to_camera=dict(translation_m=[1.670100, -0.025875, 1.522623],
                             rotation_xyzw=[0.509222, -0.503331, 0.495086, -0.492180]),
          intrinsics=dict(model='opencv_pinhole', opencv_pinhole=dict(
              focal_length=[1545.0, 1545.0], principal_point=[960.0, 560.0],
              radial=[-0.356123, 0.172545, -0.052310, 0.0, 0.0, 0.0],
              tangential=[-0.002130, 0.000464], thin_prism=[0.0, 0.0, 0.0, 0.0])),
          resolution_hw=[1080, 1920])
CAMS = {'f0': dict(name='f0', logical_id='camera_front_wide_120fov', hw=(1080, 1920), shutter_us=30_000, hood=None,
                   override=F0),
        'wide': dict(name='wide', logical_id='camera_front_wide_120fov', hw=(1080, 1920), shutter_us=30_000, hood=None,
                     override=None)}


def asl_meta(asl):
    from alpasim_utils.logs import async_read_pb_log

    async def go():
        async for e in async_read_pb_log(asl):
            if e.WhichOneof('log_entry') == 'rollout_metadata':
                return e.rollout_metadata
    return asyncio.run(go())


def find_usdz(uuid):
    c = glob.glob(os.path.join(NRE, 'scenesets', '*', f'{uuid}.usdz')) + \
        glob.glob(os.path.join(NRE, 'scenesets', '*', '**', f'{uuid}.usdz'), recursive=True)
    c = [p for p in c if '_cvpr_' not in p]
    if not c:
        raise FileNotFoundError(uuid)
    return os.path.realpath(c[0])


def export_bev(usdz, paths_xy, out):
    """Vector-map polylines (lane edges, road edges, stop lines) within 80 m of any arm's path -> bev_map.json."""
    from alpasim_utils.artifact import Artifact
    from trajdata.maps.vec_map_elements import MapElementType as T
    m = Artifact(source=usdz).map
    allxy = np.concatenate(paths_xy)
    lo, hi = allxy.min(0) - 80, allxy.max(0) + 80
    keep = lambda xy: len(xy) > 1 and ((xy >= lo) & (xy <= hi)).all(1).any()
    lines = dict(lane_edge=[], lane_center=[], road_edge=[], stop_line=[])
    for e in m.elements[T.ROAD_LANE].values():
        for ed in (e.left_edge, e.right_edge):
            if ed is not None and keep(ed.xy): lines['lane_edge'].append(np.round(ed.xy, 2).tolist())
        if keep(e.center.xy): lines['lane_center'].append(np.round(e.center.xy, 2).tolist())
    for e in m.elements[T.ROAD_EDGE].values():
        if keep(e.polyline.xy): lines['road_edge'].append(np.round(e.polyline.xy, 2).tolist())
    for e in m.elements[T.WAIT_LINE].values():
        if keep(e.polyline.xy): lines['stop_line'].append(np.round(e.polyline.xy, 2).tolist())
    json.dump(lines, open(out, 'w'))
    return {k: len(v) for k, v in lines.items()}


def render_arm(arm, rollout_dir, cams, stub, masks, out_dir, log):
    """rerender_rollout of the frozen copy with our camera list; plus actors.json (traffic boxes on the 10 Hz grid)."""
    RR.CAMERAS = [CAMS[c] for c in cams]
    run_dir = rollout_dir.split(os.sep + 'rollouts' + os.sep)[0]
    asl = os.path.join(rollout_dir, 'rollout.asl')
    usdz = find_usdz(asl_meta(asl).session_metadata.nre_uuid)
    os.makedirs(out_dir, exist_ok=True)
    res = RR.rerender_rollout(asl, usdz, run_dir, out_dir, stub, masks, log)
    # actors on the grid, for the BEV (same traffic the frames were rendered with)
    a = RR._read_asl(asl)
    ucfg = yaml.safe_load(open(os.path.join(run_dir, 'generated-user-config-0.yaml')))
    tr = RR.traffic(a, usdz, int(RR._find(ucfg, 'min_traffic_duration_us', 3_000_000)),
                    bool(RR._find(ucfg, 'smooth_trajectories', True)))
    meta = a['meta']
    dims = {x.actor_id: (x.aabb.size_x, x.aabb.size_y, x.actor_label or '') for x in meta.actor_definitions.actor_aabb}
    ego_dim = dims.get('EGO')
    grid = sorted({int(r['frame_end_us']) for r in csv.DictReader(open(os.path.join(out_dir, 'frames.csv')))})
    frames = {}
    for t in grid:
        row = []
        for tid, traj in tr.items():
            rng = traj.time_range_us
            if not (rng.start <= t < rng.stop): continue
            p = traj.interpolate_pose(t)
            v = np.asarray(p.vec3, float)
            if v[2] < -50: continue                                       # hidden (too-short) actors
            q = np.asarray(p.quat, float)
            yaw = float(np.arctan2(2 * (q[3] * q[2] + q[0] * q[1]), 1 - 2 * (q[1] ** 2 + q[2] ** 2)))
            L, W, lab = dims.get(tid, (4.5, 1.9, ''))
            row.append([tid, round(float(v[0]), 2), round(float(v[1]), 2), round(yaw, 4), round(L, 2), round(W, 2), lab])
        frames[t] = row
    gt = meta.ego_rig_recorded_ground_truth_trajectory
    gtxy = [[p.timestamp_us, round(p.pose.vec.x, 2), round(p.pose.vec.y, 2)] for p in gt.poses]
    r2a = meta.transform_ego_coords_rig_to_aabb.vec
    json.dump(dict(frames=frames, gt=gtxy, ego_dim=ego_dim, rig_to_aabb=[r2a.x, r2a.y],
                   start_us=meta.session_metadata.start_timestamp_us), open(os.path.join(out_dir, 'actors.json'), 'w'))
    return res, usdz


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('short')
    ap.add_argument('--arms', default='texec,base,alpamayo15,alpamayo2,autovla')
    ap.add_argument('--cams', default='f0,wide')
    ap.add_argument('--gpu', default='4'); ap.add_argument('--port', type=int, default=32150)
    ap.add_argument('--dir', action='append', required=True, help='arm=rollout_dir (curated_val variant)')
    a = ap.parse_args()
    import grpc
    from alpasim_grpc.v0.common_pb2 import Empty
    from alpasim_grpc.v0.sensorsim_pb2_grpc import SensorsimServiceStub
    row = dict(kv.split("=", 1) for kv in a.dir)  # cv: rollout dirs given on the command line (curated_val runs)
    row = {f"{k}_dir": v.rstrip("/") for k, v in row.items()}
    arms = a.arms.split(','); cams = a.cams.split(',')
    sdir = os.path.join(OUT, a.short); os.makedirs(sdir, exist_ok=True)
    logf = open(os.path.join(sdir, f'render_{time.strftime("%H%M%S")}.log'), 'a', buffering=1)
    log = lambda *m: (print(time.strftime('%H:%M:%S'), *m, file=logf), print(*m, flush=True))
    uu = {arm: asl_meta(os.path.join(row[f'{arm}_dir'], 'rollout.asl')).session_metadata.nre_uuid for arm in arms}
    log('nre uuids', uu)
    usdzs = {u: find_usdz(u) for u in set(uu.values())}
    link = os.path.join(NRE, LINKDIR, a.short); os.makedirs(link, exist_ok=True)
    for u, p in usdzs.items():
        dst = os.path.join(link, f'{u}.usdz')
        if not os.path.lexists(dst): os.symlink(os.path.relpath(p, link), dst)
    first_run = row[f'{arms[0]}_dir'].split(os.sep + 'rollouts' + os.sep)[0]
    spec = RR.renderer_spec(first_run)
    spec['cmd'] = spec['cmd'].replace(spec['cmd'].split('--artifact-glob=')[1].split()[0],
                                      f'/mnt/nre-data/{LINKDIR}/{a.short}/*.usdz')
    # cv: the curated_val runs were made on the B200 node; mount this box's NRE folder (where the links live) instead
    spec['volumes'] = [f'{NRE}:/mnt/nre-data' if v.endswith(':/mnt/nre-data') else f'{NRE}/ego-hoods:/mnt/ego-hoods' if v.endswith(':/mnt/ego-hoods') else v for v in spec['volumes']]
    log('volumes', spec['volumes'])
    log('renderer', spec['image'], spec['cmd'])
    name = f'cvpr_students_{a.short}_{a.port}'
    RR.start_renderer(spec, a.gpu, a.port, name)
    try:
        chan = grpc.insecure_channel(f'localhost:{a.port}', options=[('grpc.max_receive_message_length', 64 << 20),
                                                                    ('grpc.max_send_message_length', 64 << 20)])
        grpc.channel_ready_future(chan).result(timeout=1200)
        stub = SensorsimServiceStub(chan)
        masks = stub.get_available_ego_masks(Empty(), timeout=600)
        paths = []
        for arm in arms:
            od = os.path.join(sdir, arm)
            if os.path.exists(os.path.join(od, 'actors.json')) and os.path.exists(os.path.join(od, 'check.json')):
                log('have', arm); continue
            t = time.time()
            try:
                res, usdz = render_arm(arm, row[f'{arm}_dir'], cams, stub, masks, od, log)
                log('done', arm, round(time.time() - t), 's', json.dumps(res)[:600])
            except Exception:
                import traceback; log('FAILED', arm, traceback.format_exc())
        for arm in arms:
            p = os.path.join(sdir, arm, 'ego_10hz.csv')
            if os.path.exists(p):
                e = pd.read_csv(p); paths.append(e[['x', 'y']].to_numpy())
        if paths and not os.path.exists(os.path.join(sdir, 'bev_map.json')):
            log('bev', export_bev(usdzs[uu[arms[0]]], paths, os.path.join(sdir, 'bev_map.json')))
    finally:
        RR.stop_renderer(name)


if __name__ == '__main__':
    main()
