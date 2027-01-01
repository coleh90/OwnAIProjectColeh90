#!/bin/bash
# ./run.sh script.py args...   (python in isolated mode with this folder on its path; through the gate, MB in $MB)
H=$(cd "$(dirname "$0")" && pwd); S=$1; shift
exec /home/claude/bracknell/gate.sh ${MB:-300} nice -n 5 /home/claude/westway/venv/bin/python -I -c "import sys,runpy; sys.path.insert(0,'$H'); sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')" "$H/$S" "$@"
