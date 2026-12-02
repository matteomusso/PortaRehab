"""Copy the pose engine out of ../../index.html into engine_app.js, so the tests run the app's exact code."""
import os
here=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(here,'..','..','index.html'),encoding='utf8').read()
a=s.index('/* ---------- Form check: pose engine');b=s.index('/* ---------- Form check: simulated camera')
open(os.path.join(here,'engine_app.js'),'w',encoding='utf8').write(s[a:b])
print('wrote engine_app.js')
