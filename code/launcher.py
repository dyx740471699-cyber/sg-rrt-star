"""
Detached launcher: spawns the experiment as a background process
that survives the parent shell's timeout. Writes progress to experiment_output.log
"""
import subprocess
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Use DETACHED_PROCESS on Windows, preexec_fn=os.setpgrp on Unix
if sys.platform == 'win32':
    kwargs = dict(creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
else:
    kwargs = dict(preexec_fn=os.setpgrp)

log_fh = open('../experiment_output.log', 'w')

proc = subprocess.Popen(
    [sys.executable, '-u', 'full_experiment.py'],
    stdout=log_fh,
    stderr=subprocess.STDOUT,
    **kwargs
)

print(f"Launched experiment (PID={proc.pid}). Log: experiment_output.log")
print(f"The experiment will run autonomously. Monitor with:")
print(f"  tail -f experiment_output.log")
print(f"  cat experiment_output.log  (to check status)")

log_fh.write(f"Launcher PID: {os.getpid()}, Experiment PID: {proc.pid}\n")
log_fh.flush()
