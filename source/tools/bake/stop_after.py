"""Ends one of LIGHT's own old auto.py helpers as soon as its running card turn is over. python stop_after.py <pid of auto.py> <pid of its turn>"""
import sys,time,subprocess
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); import bake as B
a,t=map(int,sys.argv[1:3]); t0=time.time()
c=subprocess.run(['powershell','-NoProfile','-Command',f'(Get-CimInstance Win32_Process -Filter "ProcessId={a}").CommandLine'],capture_output=True,text=True).stdout
assert 'sitting-up' in c.replace('\\','/') and 'auto.py' in c,c
while B.alive(t) and time.time()-t0<240: time.sleep(.2)
print('turn over after',round(time.time()-t0),'s, ending helper',a, subprocess.run(['taskkill','/PID',str(a),'/T','/F'],capture_output=True,text=True).stdout.strip())
