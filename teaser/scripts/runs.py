"""Run lookup + front-camera frame access for the teaser (read-only on every run folder)."""
import json, os, subprocess
import numpy as np
from PIL import Image

DATA = '/mnt/efs/data/AgentDriver/agentic_driver_data/trials'
ABL = f'{DATA}/adam-nov15-ablation'
ABL_DEV01 = f'{ABL}/claude_ablo01_actions_6ea0_claude-opus-5-5'
ABL_EVAL = {
    'ablo01': f'{ABL}/eval/claude_ablo01_actions_6ea0_claude-opus-5-5',
    'ablo04': f'{ABL}/eval/claude_ablo04_width_4cd2_claude-opus-5-5',
    'ablo05': f'{ABL}/eval/claude_ablo05_intermediate_6fc3_claude-opus-5-5',
    'ablo06': f'{ABL}/eval/claude_ablo06_memory_603f_claude-opus-5-5',
    'ablo07': f'{ABL}/eval/claude_ablo07_pass_88a0_claude-opus-5-5',
    'ablo08': f'{ABL}/eval/claude_ablo08_reverse_cfd6_claude-opus-5-5',
    'ablo09': f'{ABL}/eval/claude_ablo09_backoff_19b5_claude-opus-5-5',
    'ablo10': f'{ABL}/eval/claude_ablo10_gapread_365f_claude-opus-5-5',
    'ablo11': f'{ABL}/eval/claude_ablo11_bevturn_c5cf_claude-opus-5-5',
}
FULL = f'{DATA}/adam-nov15-fullhugsim'
TEACHER = {f'rep{i}': f'{FULL}/rep{i}/claude_nov13_final_5bed_claude-opus-5-5' for i in (1, 2, 3)}
STUDENT = '/mnt/efs/users/rod/hugsim_garage_runs/official436'


def student_dir(dataset, run, arm):
    return f'{STUDENT}/{dataset}_recogdrive_vlm_{arm}/{run}'


def end_reason(run_dir):
    return json.load(open(os.path.join(run_dir, 'eval.json'))).get('end_reason')


def video_frames(run_dir, cache_root='/opt/dlami/nvme/rod/scratch/v2/frames'):
    """Front camera frames (top-middle 800x450 panel of video.mp4, 4 Hz) as a list of PIL images, cached as PNG."""
    key = run_dir.replace('/', '_').strip('_')
    d = os.path.join(cache_root, key)
    if not os.path.isdir(d) or not os.listdir(d):
        try:
            os.makedirs(d, exist_ok=True)
        except PermissionError:
            # shared cache not writable here: keep our own next to the teaser (ignored by git)
            d = os.path.join(os.path.dirname(__file__), '..', '.cache', 'frames', key)
            os.makedirs(d, exist_ok=True)
    if not os.listdir(d):
        rem = os.path.join(os.path.dirname(__file__), '..', 'node_modules', '@remotion', 'compositor-linux-x64-gnu')
        ff = os.path.join(rem, 'ffmpeg') if os.path.exists(os.path.join(rem, 'ffmpeg')) else 'ffmpeg'
        env = dict(os.environ, LD_LIBRARY_PATH=rem) if ff != 'ffmpeg' else None
        subprocess.run([ff, '-v', 'error', '-y', '-i', os.path.join(run_dir, 'video.mp4'),
                        '-vf', 'crop=800:450:800:0', os.path.join(d, '%04d.png')], check=True, env=env)
    files = sorted(os.listdir(d))
    return [os.path.join(d, f) for f in files]


def log_rows(run_dir):
    p = os.path.join(run_dir, 'claude_driver', 'log.jsonl')
    if not os.path.exists(p):
        return []
    return [json.loads(l) for l in open(p)]
