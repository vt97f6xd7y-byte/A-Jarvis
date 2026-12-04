"""Trim a finished vertical Short to its best part and add a hook line at the top.

usage: python3 polish.py IN.mp4 OUT.mp4 START END "HOOK TEXT"

START/END are seconds into IN.mp4. The hook is wrapped to two lines and drawn
in a dark box near the top, below the Shorts UI, for the whole clip.
"""
import os
import subprocess
import sys
import tempfile
import textwrap

FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"


def polish(src, dst, start, end, hook, width=20):
    lines = textwrap.wrap(hook, width) or [""]
    with tempfile.TemporaryDirectory() as td:
        filters = []
        size, gap, top = 68, 14, 190
        for i, line in enumerate(lines[:3]):
            tf = os.path.join(td, f"l{i}.txt")
            open(tf, "w").write(line)
            y = top + i * (size + gap)
            filters.append(
                f"drawtext=fontfile={FONT}:textfile={tf}:fontsize={size}:fontcolor=white:"
                f"x=(w-text_w)/2:y={y}:box=1:boxcolor=black@0.78:boxborderw=18:"
                f"borderw=0"
            )
        tmp = dst + ".tmp.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-ss", str(start), "-to", str(end), "-i", src,
            "-vf", ",".join(filters), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", tmp,
        ], check=True)
        os.replace(tmp, dst)


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    polish(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5])
