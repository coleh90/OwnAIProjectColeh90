# Results

Python 3.12.3 on Linux; Python 3.11 and Unreal on Windows were not available.

`python3 finding_1.py`:

```text
retry says already installed: True
timetable missing: True ; walk hook installed: False
exit: 1
```

The test interrupts the real installer immediately before its second target write, then reconstructs its state as after a process restart.
