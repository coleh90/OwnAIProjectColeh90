"""Claude, 25 Dec 2026: runs at the start of an editor that was opened with one of my two start files.  The same remote channel as c00d_session_channels.py, and a file queue of my own.  Both end when the editor closes."""
for p in (r'C:/Town/Scripts/claude_2026-12-05/unreal/c00d_session_channels.py', r'C:/Town/Data/Incoming/Claude_2026-12-24/render_jobs/ueq_session.py'):
    try: exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), {'__name__': '__claude_start__'})
    except Exception as e: import unreal; unreal.log_warning('Claude start: %s: %r' % (p, e))
