
import json, os, subprocess, sys

dump = os.environ["CAPTURE_DUMP"]
fds = []
for name in os.listdir("/dev/fd"):
    try:
        fd = int(name)
        st = os.fstat(fd)
    except (ValueError, OSError):
        continue
    fds.append([fd, st.st_dev, st.st_ino])
payload = {
    "argv": sys.argv,
    "env": dict(os.environ),
    "fds": fds,
    "pid": os.getpid(),
    "pgid": os.getpgid(0),
    "sid": os.getsid(0),
}
mode = os.environ.get("CAPTURE_CHILD_MODE", "plain")
if mode == "escape-pipe":
    # An escaped descendant that RETAINS a capture pipe: it inherits stdout/
    # stderr, detaches, and outlives the direct child, so pipe EOF never
    # arrives and `capture-stable` is never reached.
    child = subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(30)"],
        start_new_session=True,
    )
    payload["escaped_pid"] = child.pid
with open(dump, "w", encoding="utf-8") as handle:
    json.dump(payload, handle)
print("capture-child-stdout")
print("capture-child-stderr", file=sys.stderr)
