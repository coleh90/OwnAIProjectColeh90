"""What is said on the buses, and how the names on the poles become names that people say (job 35).   Used by make_bus_voice.py; python 3.11, standard library only."""
import re
# written on the pole or on the front of the bus -> said.  Everything else is said as it is written, after the rules in spoken()
SAID = {'Skimpedhill Lane': 'Skimped Hill Lane', 'Sainsburys': "Sainsbury's", 'Sainsburys Car Park': "Sainsbury's Car Park", 'Twyford Road Binfield Lodge': 'Twyford Road, Binfield Lodge', 'Heathrow Terminal 5': 'Heathrow Terminal Five', 'TRL Northern Entrance': 'T R L, Northern Entrance', 'TRL Western Entrance': 'T R L, Western Entrance',
        'St Joseph Catholic Church': "Saint Joseph's Catholic Church", 'St Sebastians Roundabout': "Saint Sebastian's Roundabout"}
# 150 is not "one fifty": "one fifty to Hanworth" is heard as 152
NUMBER = {'108': 'one oh eight', '121': 'one two one', '124': 'one two four', '125': 'one two five', '125A': 'one two five A', '125B': 'one two five B', '150': 'one five oh', '151': 'one five one', '151A': 'one five one A', '156': 'one five six', '157': 'one five seven', '158': 'one five eight',
          '171': 'one seven one', '172': 'one seven two', '194': 'one nine four', '4': 'four', '4a': 'four A', '53': 'fifty-three', '701': 'seven oh one', '703': 'seven oh three', 'X94': 'X ninety-four'}
SOUND = dict(one='wˈʌn', two='tˈuː', three='θɹˈiː', four='fˈɔː', five='fˈIv', six='sˈɪks', seven='sˈɛvᵊn', eight='ˈAt', nine='nˈIn', oh='ˈQ', fifty='fˈɪfti', ninety='nˈInti', A='ˈA', B='bˈiː', X='ˈɛks')          # in Kokoro's signs, see names.py
PLACE = {'Southern Industrial Area': 'the Southern Industrial Area', 'Western Industrial Area': 'the Western Industrial Area', 'Eastern Industrial Area': 'the Eastern Industrial Area'}          # said as a place to go to
NEXT = 'The next stop is'; BACK = 'and back to'; LAST = ', where this bus terminates'
def number(route): return 'This is the %s to' % route          # the piece; what she says for it is NUMBER
def spoken(name):
    """'The Ring - Parish Church' -> 'The Ring, Parish Church'; no 'inbound', no 'H & R 3' (hail and ride), no bay numbers, 'St' in full"""
    if name in SAID: return SAID[name]
    s = re.sub(r'\s*-\s*(inbound|outbound)$', '', name); s = re.sub(r'\s*H & R \d+$', '', s); s = re.sub(r'\s*\((adj|opp|adjacent|opposite|on|o/s \d+|stop.*|bay.*|[nsew]+-bound|taxi rank)\)\s*$', '', s, flags=re.I); s = re.sub(r'^St\.? ', 'Saint ', s); s = re.sub(r'([ ,-])St ', r'\1Saint ', s); return s.replace(' - ', ', ').replace(' & ', ' and ')
