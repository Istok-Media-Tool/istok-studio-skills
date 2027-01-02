# The code is in basic/scripts/groq_stt.py: change it there. (Not a symlink: Windows turns those into text files.)
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "basic", "scripts", "groq_stt.py")
with open(__file__, encoding="utf-8") as _f:
    exec(compile(_f.read(), __file__, "exec"))
