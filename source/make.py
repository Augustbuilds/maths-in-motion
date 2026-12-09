"""Render an ibeWonder post.

    python3 make.py posts/p001_bee_hexagons.py                 # video only
    python3 make.py posts/p001_bee_hexagons.py --music music/track.mp3
    python3 make.py posts/p001_bee_hexagons.py --music m.mp3 --voice vo.mp3   # optional voiceover
    python3 make.py posts/p001_bee_hexagons.py --draft         # fast low-fps preview

Output: out/<post>.mp4 (+ out/<post>_cover.png)
"""
import argparse, glob, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("post")
ap.add_argument("--music"); ap.add_argument("--voice")
ap.add_argument("--music-vol", type=float, default=0.55)
ap.add_argument("--music-start", type=float, default=0.0, help="seconds into the track to start")
ap.add_argument("--draft", action="store_true")
ap.add_argument("--repeat", type=int, default=1, help="play the loop N times in the file")
a = ap.parse_args()

post = os.path.abspath(a.post)
name = os.path.splitext(os.path.basename(post))[0]
scene = re.search(r"class (\w+)\(WonderLoop\)", open(post).read()).group(1)
media = os.path.join(HERE, ".media")
fps = "15" if a.draft else "60"
subprocess.run(["manim", "-qh", "--fps", fps, "--disable_caching", "--media_dir", media,
                post, scene], check=True, cwd=os.path.dirname(post))
raw = max(glob.glob(os.path.join(media, "videos", "**", f"{scene}.mp4"), recursive=True), key=os.path.getmtime)

os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
out = os.path.join(HERE, "out", f"{name}{'_draft' if a.draft else ''}.mp4")
if a.repeat > 1:
    rep = raw.replace(".mp4", f"_x{a.repeat}.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", str(a.repeat - 1), "-i", raw, "-c", "copy", rep], check=True)
    raw = rep
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                      "-of", "csv=p=0", raw]).decode())

if not (a.music or a.voice):
    shutil.copy(raw, out)
else:
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", raw]
    filt, mix = [], []
    i = 1
    if a.music:
        cmd += ["-ss", str(a.music_start), "-i", a.music]
        filt.append(f"[{i}:a]atrim=0:{dur},volume={a.music_vol},afade=t=in:d=0.6,"
                    f"afade=t=out:st={dur-2.5}:d=2.5[m]"); mix.append("[m]"); i += 1
    if a.voice:
        cmd += ["-i", a.voice]
        filt.append(f"[{i}:a]volume=1.0,apad[v]"); mix.append("[v]")
        if a.music:  # duck music under voice
            filt[0] = filt[0].replace(f"volume={a.music_vol}", f"volume={a.music_vol*0.45}")
    filt.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0,atrim=0:{dur}[a]")
    cmd += ["-filter_complex", ";".join(filt), "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out]
    subprocess.run(cmd, check=True)

# post caption (hook)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(post))
import importlib.util
spec = importlib.util.spec_from_file_location("post", post); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
_s = getattr(mod, scene); open(out.replace(".mp4", "_caption.txt"), "w").write(_s.HOOK + "\n\n— " + _s.TOPIC + "\n")
# cover frame
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "4.0", "-i", out, "-frames:v", "1",
                out.replace(".mp4", "_cover.png")], check=True)
print("done ->", out)
