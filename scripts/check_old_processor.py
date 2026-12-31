"""Shows that a program can tell its message on a processor without AVX2:  python scripts/check_old_processor.py PROGRAM.exe

Starts the program, goes through it one instruction at a time, answers "no" when it asks Windows for AVX2, and looks at every
instruction of the program itself for one that such a processor does not know (its code begins with C4, C5 or 62). It stops the
program when it calls MessageBoxA or WriteFile, so no window opens. Windows only.
"""
import ctypes as c, ctypes.wintypes as w, os, struct, sys, tempfile
k = c.WinDLL('kernel32', use_last_error=True)
u = c.WinDLL('user32')
for f, r, a in [('OpenThread', w.HANDLE, [w.DWORD, w.BOOL, w.DWORD]), ('ReadProcessMemory', w.BOOL, [w.HANDLE, c.c_void_p, c.c_void_p, c.c_size_t, c.c_void_p]),
                ('WriteProcessMemory', w.BOOL, [w.HANDLE, c.c_void_p, c.c_void_p, c.c_size_t, c.c_void_p]),
                ('GetThreadContext', w.BOOL, [w.HANDLE, c.c_void_p]), ('SetThreadContext', w.BOOL, [w.HANDLE, c.c_void_p]),
                ('GetModuleHandleW', c.c_void_p, [w.LPCWSTR]), ('GetProcAddress', c.c_void_p, [c.c_void_p, c.c_char_p]), ('TerminateProcess', w.BOOL, [w.HANDLE, w.UINT])]:
    getattr(k, f).restype, getattr(k, f).argtypes = r, a


class StartupInfo(c.Structure):
    _fields_ = [('cb', w.DWORD), ('rest', c.c_byte * 100)]


class ProcessInfo(c.Structure):
    _fields_ = [('process', w.HANDLE), ('thread', w.HANDLE), ('pid', w.DWORD), ('tid', w.DWORD)]


def address(dll, name): return k.GetProcAddress(k.GetModuleHandleW(dll), name)


def main(path):
    # Where these functions are is the same in every program until Windows starts again.
    ask = {address('kernel32', b'IsProcessorFeaturePresent'), address('kernelbase', b'IsProcessorFeaturePresent')}
    tell = {address('user32', b'MessageBoxA'): 'MessageBoxA', address('kernel32', b'WriteFile'): 'WriteFile'}
    si, pi = StartupInfo(), ProcessInfo()
    si.cb = 104
    if not k.CreateProcessW(path, None, None, None, False, 2 | 0x08000000, None, None, c.byref(si), c.byref(pi)): raise c.WinError(c.get_last_error())
    ev = (c.c_byte * 176)()
    raw = c.create_string_buffer(1232 + 16)
    ctx = c.addressof(raw) + (-c.addressof(raw) % 16)
    off = lambda n: c.c_uint64.from_address(ctx + n)

    def read(at, n):
        b = c.create_string_buffer(n)
        return b.raw if k.ReadProcessMemory(pi.process, at, b, n, None) else b''

    def get():
        c.c_uint32.from_address(ctx + 0x30).value = 0x10000B
        assert k.GetThreadContext(pi.thread, ctx)

    def put(): assert k.SetThreadContext(pi.thread, ctx)

    def stop_at(at):
        old = read(at, 1)
        k.WriteProcessMemory(pi.process, at, b'\xcc', 1, None)
        k.FlushInstructionCache(pi.process, None, 0)
        return old

    base = size = entry = 0
    waits = {}          # address -> the byte that was there
    own = asked = 0
    bad, out = [], None
    try:
        while out is None:
            if not k.WaitForDebugEvent(ev, 20000): sys.exit('nothing happens any more')
            code, pid, tid = struct.unpack_from('<III', ev, 0)
            answer = 0x10002
            if code == 3:
                base = struct.unpack_from('<Q', ev, 16 + 24)[0]
                pe = base + struct.unpack('<I', read(base + 0x3c, 4))[0]
                entry = base + struct.unpack('<I', read(pe + 0x28, 4))[0]
                size = struct.unpack('<I', read(pe + 0x50, 4))[0]
                waits[entry] = stop_at(entry)
            elif code == 5: sys.exit(f'the program ended by itself after {own} instructions, asked {asked} time(s), code {struct.unpack_from("<I", ev, 16)[0]:#x}')
            elif code == 1:
                why = struct.unpack_from('<I', ev, 16)[0]
                at = struct.unpack_from('<Q', ev, 32)[0]
                if why == 0x80000003 and at in waits or why == 0x80000004:
                    if tid != pi.tid: pass
                    else:
                        get()
                        if why == 0x80000003:
                            k.WriteProcessMemory(pi.process, at, waits.pop(at), 1, None)
                            k.FlushInstructionCache(pi.process, None, 0)
                            off(0xF8).value = at
                        rip = off(0xF8).value
                        if rip in ask and off(0x80).value & 0xFFFFFFFF == 40:
                            # The answer is no.
                            sp = off(0x98).value
                            off(0xF8).value = rip = struct.unpack('<Q', read(sp, 8))[0]
                            off(0x98).value = sp + 8
                            off(0x78).value = 0
                            asked += 1
                        if rip in tell and asked: out = tell[rip]; text = read(off(0x88).value, 200).split(b'\0')[0]
                        elif base <= rip < base + size:
                            own += 1
                            if read(rip, 1) in (b'\xc4', b'\xc5', b'\x62'): bad.append(hex(rip - base))
                        f = c.c_uint32.from_address(ctx + 0x44)
                        f.value |= 0x100
                        put()
                elif why != 0x80000003: answer = 0x80010001
            k.ContinueDebugEvent(pid, tid, answer)
    finally:
        k.TerminateProcess(pi.process, 0)
    print(f'{own} instructions of the program up to {out}; asked for AVX2 {asked} time(s); it says: {text.decode()!r}')
    print('needs AVX before that: ' + (', '.join(bad[:20]) if bad else 'nothing'))
    return 1 if bad else 0


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as d:
        # If the check is missing, the program goes on; then it must not find the folders of the user.
        for n in ('DATA', 'CACHE', 'THEIRS'): os.environ['LABSETUP_BLOOD_' + n] = d
        sys.exit(main(sys.argv[1]))
