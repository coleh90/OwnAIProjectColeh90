"""Who holds the memory of this PC?  Needs no Unreal; best run while Unreal is CLOSED, because 35 to 36 GB are promised to other programs before it even starts.  It only looks, and only at names of programs and sizes.      Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET.
On the PC, any Python:   exec(open(r'C:\\Users\\user\\Documents\\Project Bracknell\\Data\\Incoming\\Claude_2026-12-24\\w3\\w9_mem_who.py').read()); who()
If a list stays empty the Python there may not look at other programs: then the same by hand: Task Manager, Details, right click on a column's name, Select columns, "Commit size", click on it.
Pages: Win32_Process (PageFileUsage in kilobytes = what the program was promised, WorkingSetSize in bytes = in the RAM), Win32_PageFileUsage, Win32_PageFileSetting, Win32_ComputerSystem, Win32_LogicalDisk, GetPerformanceInfo (learn.microsoft.com)."""
import collections, ctypes, os, re, subprocess
GB = 2.0 ** 30
PS = "$ErrorActionPreference='SilentlyContinue'; " + '; '.join((
    "Get-CimInstance Win32_Process | ForEach-Object { 'P|'+$_.Name+'|'+$_.PageFileUsage+'|'+$_.WorkingSetSize }",
    "Get-CimInstance Win32_PageFileUsage | ForEach-Object { 'F|'+$_.Name+'|'+$_.AllocatedBaseSize+'|'+$_.CurrentUsage+'|'+$_.PeakUsage }",
    "Get-CimInstance Win32_PageFileSetting | ForEach-Object { 'S|'+$_.Name+'|'+$_.InitialSize+'|'+$_.MaximumSize }",
    "Get-CimInstance Win32_ComputerSystem | ForEach-Object { 'A|'+$_.AutomaticManagedPagefile }",
    "Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | ForEach-Object { 'D|'+$_.DeviceID+'|'+$_.Size+'|'+$_.FreeSpace }",
    "Get-CimInstance Win32_OperatingSystem | ForEach-Object { 'T|'+$_.LastBootUpTime }",
    "'END'"))
class _Perf(ctypes.Structure): _fields_ = [('cb', ctypes.c_uint32)] + [(n, ctypes.c_size_t) for n in ('commit', 'limit', 'peak', 'phys', 'avail', 'cache', 'kernel', 'paged', 'nonpaged', 'page')] + [(n, ctypes.c_uint32) for n in ('handles', 'processes', 'threads')]
def perf():
    p = _Perf(); p.cb = ctypes.sizeof(_Perf); k = ctypes.windll.kernel32; k.K32GetPerformanceInfo.argtypes = [ctypes.c_void_p, ctypes.c_uint32]; k.K32GetPerformanceInfo(ctypes.byref(p), p.cb); return {n: getattr(p, n) * p.page / GB for n in ('commit', 'limit', 'peak', 'phys', 'avail', 'paged', 'nonpaged')}
def report(text, q):
    """the table, from what PowerShell wrote and the sums of Windows"""
    Q = collections.defaultdict(list); num = lambda v: float(v.replace(',', '.') or 0); C = {}
    for l in text.splitlines(): r = l.strip().split('|'); Q[r[0]].append(r[1:])
    for n, c, w in Q['P']: r = C.setdefault(n, [0.0, 0.0, 0]); r[0] += num(c) * 1024 / GB; r[1] += num(w) / GB; r[2] += 1
    L = sorted(C.items(), key=lambda r: -r[1][0]); s = sum(r[0] for _, r in L); O = ['Windows has promised %.1f of %.1f GB (most since the start %.1f), left %.1f.   RAM %.1f, free %.1f' % (q['commit'], q['limit'], q['peak'], q['limit'] - q['commit'], q['phys'], q['avail']), 'GB promised / GB in the RAM / how many']
    O += ['%7.2f %7.2f %5d  %s' % (r[0], r[1], r[2], n) for n, r in L[:25]]; O += ['%7.2f  all programs together (%d);  %.1f GB more are held by Windows, drivers and shared memory (of it lists of Windows %.1f + %.1f)' % (s, sum(r[2] for _, r in L), q['commit'] - s, q['paged'], q['nonpaged'])]
    O += ['page file managed by Windows: %s' % (Q['A'][0][0] if Q['A'] else '?')] + ['page file %s: %s MB now, %s used, %s most' % tuple(r) for r in Q['F']] + ['own setting %s: from %s to %s MB' % tuple(r) for r in Q['S']] + ['drive %s %.0f GB, free %.0f; an eighth of it = %.0f' % (r[0], num(r[1]) / GB, num(r[2]) / GB, num(r[1]) / GB / 8) for r in Q['D']] + ['Windows started %s' % r[0] for r in Q['T']]
    if 'END' not in Q or not L: O.append('NOT COMPLETE: this Python may not look at other programs; use the Task Manager as written above')
    return '\n'.join(O)
def who():
    s = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', PS], capture_output=True, creationflags=0x08000000, timeout=60).stdout.decode('utf-8', 'replace'); print(report(s, perf()))
