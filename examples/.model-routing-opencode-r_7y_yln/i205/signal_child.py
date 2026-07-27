
import os, signal, sys, time

signal.signal(signal.SIGTERM, signal.SIG_IGN)
with open(os.environ["CAPTURE_PIDFILE"], "w", encoding="utf-8") as handle:
    handle.write(str(os.getpid()))
sys.stdout.flush()
time.sleep(60)
