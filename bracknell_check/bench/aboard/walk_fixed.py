"""walk.py with aboard_fixed in place of aboard_r1.   python3 walk_fixed.py t701"""
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aboard_fixed
sys.modules['aboard_r1'] = aboard_fixed
runpy.run_path(os.path.join(HERE, 'walk.py'), run_name='__main__')
