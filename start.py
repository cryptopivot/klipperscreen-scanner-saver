# Starts KlipperScreen with our screen saver. Its own files stay as they are. If anything of ours breaks, it starts the plain way.
import os, runpy, sys, traceback
ME = os.path.dirname(os.path.abspath(__file__)); KS = os.path.expanduser("~/KlipperScreen")
sys.path[0:1] = [KS]; sys.path.append(ME); os.chdir(KS); sys.argv[0] = os.path.abspath(__file__)
try: import saver       # noqa: F401
except Exception: traceback.print_exc()
runpy.run_path(os.path.join(KS, "screen.py"), run_name="__main__")
