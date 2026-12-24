import sys,time;sys.path.insert(0,'.')
from kit import *;import parts,pickle
reset();t=time.time();parts.parts();print('time',round(time.time()-t))
pickle.dump({k:{a:b for a,b in v.items() if a!='o'} for k,v in OUT.items()},open('parts.pkl','wb'));bpy.ops.wm.save_as_mainfile(filepath='/home/claude/bl/parts.blend')
