"""shared: paths, python path for SUMO tools"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = ROOT + '/work'; OUT = ROOT + '/out'; LIB = ROOT + '/lib'
SUMO_HOME = LIB + '/sumo'; os.environ['SUMO_HOME'] = SUMO_HOME
BIN = SUMO_HOME + '/bin'
for p in (LIB, SUMO_HOME + '/tools'):
    if p not in sys.path: sys.path.insert(0, p)
XMAX, YMAX = 5000.0, 7000.0
TIMES = ['0430', '0540', '0800', '1400', '1730', '2020', '2135', '2210', '2345']
NETPKL = ROOT + '/../buses_north/work/net_all.pkl'
