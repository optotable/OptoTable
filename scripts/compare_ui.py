"""Compares our window with LabSetup's own: the same project, size, theme and view in both.

  python scripts/compare_ui.py --theirs <labsetup.exe> --ours <optotable.exe> --settings <folder> --out <folder> [--theme dark|light]

Both programs start with a copy of testdata/demo.labsetup. LabSetup gets its own settings folder, so the
user's settings and windows stay as they are. For 3D and 2D, at 1440x860 and maximised, the script saves
both pictures side by side and their difference, and prints where the main edges are. Windows only; needs
Pillow and numpy. Clicks are sent to these two windows alone, not to the mouse.
"""
import argparse, json, os, shutil, subprocess
import numpy as np
from PIL import ImageChops
import ctypes, time, sys
from ctypes import wintypes as W
from PIL import Image
u=ctypes.windll.user32; g=ctypes.windll.gdi32
u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
u.GetDC.restype=g.CreateCompatibleDC.restype=g.CreateCompatibleBitmap.restype=g.SelectObject.restype=ctypes.c_void_p
for f,a in ((g.CreateCompatibleDC,1),(g.DeleteDC,1),(g.DeleteObject,1)): f.argtypes=[ctypes.c_void_p]*a
g.CreateCompatibleBitmap.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int]
g.SelectObject.argtypes=[ctypes.c_void_p]*2
g.GetDIBits.argtypes=[ctypes.c_void_p,ctypes.c_void_p,W.UINT,W.UINT,ctypes.c_void_p,ctypes.c_void_p,W.UINT]
u.PrintWindow.argtypes=[ctypes.c_void_p,ctypes.c_void_p,W.UINT]; u.ReleaseDC.argtypes=[ctypes.c_void_p]*2; u.GetDC.argtypes=[ctypes.c_void_p]
u.PostMessageW.argtypes=[ctypes.c_void_p,W.UINT,ctypes.c_size_t,ctypes.c_ssize_t]
u.SetWindowPos.argtypes=[ctypes.c_void_p,ctypes.c_void_p]+[ctypes.c_int]*4+[W.UINT]
u.ShowWindowAsync.argtypes=[ctypes.c_void_p,ctypes.c_int]
u.GetWindowRect.argtypes=u.GetClientRect.argtypes=u.ClientToScreen.argtypes=[ctypes.c_void_p,ctypes.c_void_p]
CB=ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_void_p)
def find(pid):
    out=[]
    def cb(h,_):
        p=W.DWORD(); u.GetWindowThreadProcessId(ctypes.c_void_p(h),ctypes.byref(p))
        if p.value==pid and u.IsWindowVisible(ctypes.c_void_p(h)):
            r=W.RECT(); u.GetWindowRect(h,ctypes.byref(r)); out.append(((r.right-r.left)*(r.bottom-r.top),h))
        return True
    u.EnumWindows(CB(cb),None); return max(out)[1]
def rects(h):
    r=W.RECT(); c=W.RECT(); p=W.POINT(0,0); u.GetWindowRect(h,ctypes.byref(r)); u.GetClientRect(h,ctypes.byref(c)); u.ClientToScreen(h,ctypes.byref(p))
    return r,c,p
def place(h,w=1440,hh=860,mx=False):
    """The picture area (without borders) gets w x hh; or maximised."""
    if mx: u.ShowWindowAsync(h,3); time.sleep(.8); return
    u.ShowWindowAsync(h,4); time.sleep(.4)
    for _ in range(2):
        r,c,p=rects(h); u.SetWindowPos(h,None,40,40,w+(r.right-r.left)-c.right,hh+(r.bottom-r.top)-c.bottom,0x14); time.sleep(.5)
def snap(h,path=None):
    r,c,p=rects(h); w,hh=r.right-r.left,r.bottom-r.top
    s=u.GetDC(None); d=g.CreateCompatibleDC(s); b=g.CreateCompatibleBitmap(s,w,hh); g.SelectObject(d,b)
    u.PrintWindow(h,d,2)
    class BI(ctypes.Structure): _fields_=[('s',W.DWORD),('w',W.LONG),('h',W.LONG),('p',W.WORD),('b',W.WORD),('x',W.DWORD*6)]
    i=BI(40,w,-hh,1,32); buf=ctypes.create_string_buffer(w*hh*4); g.GetDIBits(d,b,0,hh,buf,ctypes.byref(i),0)
    g.DeleteDC(d); g.DeleteObject(b); u.ReleaseDC(None,s)
    im=Image.frombuffer('RGB',(w,hh),buf,'raw','BGRX',0,1)
    x,y=p.x-r.left,p.y-r.top
    # Maximised: only what is on the screen.
    if u.IsZoomed(ctypes.c_void_p(h)):
        a=W.RECT(); u.SystemParametersInfoW(48,0,ctypes.byref(a),0)
        im=im.crop((a.left-r.left,a.top-r.top,a.right-r.left,a.bottom-r.top))
    else: im=im.crop((x,y,x+c.right,y+c.bottom))
    if path: im.save(path)
    return im
def org(h):
    """Client coordinates of the picture's corner."""
    r,c,p=rects(h)
    if u.IsZoomed(ctypes.c_void_p(h)):
        a=W.RECT(); u.SystemParametersInfoW(48,0,ctypes.byref(a),0); return a.left-p.x,a.top-p.y
    return 0,0
def lp(h,x,y): ox,oy=org(h); return ((int(y+oy)&0xffff)<<16)|(int(x+ox)&0xffff)
def move(h,x,y,btn=0): u.PostMessageW(h,0x200,btn,lp(h,x,y)); time.sleep(.02)
def click(h,x,y,right=False,n=1):
    dn,up,k=(0x204,0x205,2) if right else (0x201,0x202,1)
    move(h,x,y)
    for _ in range(n): u.PostMessageW(h,dn,k,lp(h,x,y)); time.sleep(.03); u.PostMessageW(h,up,0,lp(h,x,y)); time.sleep(.03)
    time.sleep(.15)
def drag(h,x0,y0,x1,y1,steps=20,right=False,wait=.012):
    dn,up,k=(0x204,0x205,2) if right else (0x201,0x202,1)
    move(h,x0,y0); u.PostMessageW(h,dn,k,lp(h,x0,y0)); time.sleep(.03)
    for i in range(1,steps+1): u.PostMessageW(h,0x200,k,lp(h,x0+(x1-x0)*i/steps,y0+(y1-y0)*i/steps)); time.sleep(wait)
    u.PostMessageW(h,up,0,lp(h,x1,y1)); time.sleep(.15)
def key(h,vk): u.PostMessageW(h,0x100,vk,1); time.sleep(.03); u.PostMessageW(h,0x101,vk,0xC0000001-(1<<32)); time.sleep(.1)
def text(h,s):
    for ch in s: u.PostMessageW(h,0x102,ord(ch),1); time.sleep(.01)
    time.sleep(.15)


def edge(im, way, at, lo, hi, reach=9):
    """The strongest straight edge near `at`: way h looks along a row, v along a column."""
    a = np.asarray(im).astype(int)
    g = np.abs(np.diff(a, axis=0 if way == 'h' else 1)).sum(2)
    s = np.median(g[at - reach:at + reach, lo:hi], axis=1) if way == 'h' else np.median(g[lo:hi, at - reach:at + reach], axis=0)
    return int(at - reach + s.argmax() + 1) if s.max() >= 2 else None

def places(w, h, flat):
    """The main edges: name, direction, where LabSetup's sources put it, and the free stretch to look at."""
    left = 280 if flat else 260
    out = [('menu bar, bottom', 'h', 28, 560, 900), ('ribbon tabs, bottom', 'h', 52, 420, 760), ('ribbon, bottom', 'h', 116, 180, left - 5),
           ('panel tabs, bottom', 'h', 150, 200, left - 5), ('left panel, right side', 'v', left, 170, h - 300), ('right panel, left side', 'v', w - 300, 180, h - 300),
           ('status bar, top', 'h', h - 24, w - 290, w - 5)]
    if flat: return out + [('page, left', 'v', 296, 200, h - 100), ('page, top', 'h', 169, 400, w - 400), ('page, right', 'v', w - 316, 200, h - 100), ('page, bottom', 'h', h - 40, 400, w - 400)]
    return out + [('view bar, bottom', 'h', 152, 910, w - 320), ('bottom panel, top', 'h', h - 284, 300, w - 340), ('bottom panel tabs, bottom', 'h', h - 250, w - 420, w - 345)]

def start(exe, folder, theme, theirs, settings):
    demo = os.path.join(folder, 'demo.labsetup'); shutil.copy('testdata/demo.labsetup', demo)
    env = dict(os.environ)
    args = [os.path.abspath(exe), demo]
    if theirs:
        base = json.load(open(os.path.join(settings, 'settings.base.json'), encoding='utf8')); base['theme'] = theme
        own = os.path.join(folder, 'settings.json'); json.dump(base, open(own, 'w', encoding='utf8'))
        env.update(LABSETUP_SETTINGS=own, LABSETUP_AUTOSAVE_DIR=os.path.join(folder, 'auto'), LABSETUP_STOCK=os.path.join(folder, 'stock.json'), APPDATA=os.path.join(folder, 'app'), LOCALAPPDATA=os.path.join(folder, 'local'))
    elif theme == 'light': args.append('--light')
    p = subprocess.Popen(args, env=env)
    for _ in range(100):
        time.sleep(.1)
        try:
            find(p.pid); break
        except ValueError: pass
    return p

if __name__ == '__main__':
    q = argparse.ArgumentParser()
    for n in ('theirs', 'ours', 'settings', 'out'): q.add_argument('--' + n, required=True)
    q.add_argument('--theme', default='dark'); o = q.parse_args()
    apps = []; worst = 0
    try:
        for who, exe in (('theirs', o.theirs), ('ours', o.ours)):
            f = os.path.join(os.path.abspath(o.out), who); os.makedirs(f, exist_ok=True)
            apps.append(start(exe, f, o.theme, who == 'theirs', o.settings))
        time.sleep(5); wins = [find(p.pid) for p in apps]
        for size in ('1440x860', 'maximised'):
            for h in wins: place(h, mx=size == 'maximised')
            for view in ('3D', '2D'):
                pics = []
                for h in wins:
                    r = rects(h)[1]; wide = r.right
                    x = min(max((wide - 240) / 2, 780), wide - 252)
                    click(h, x + 60 if view == '3D' else x + 179, 84); move(h, wide - 100, 60)
                time.sleep(2.2)
                pics = [snap(h).convert('RGB') for h in wins]
                a, b = pics; name = os.path.join(o.out, f'{o.theme}-{view}-{size}')
                if a.size != b.size: print('sizes differ', a.size, b.size); b = b.crop((0, 0, *a.size))
                w, h = a.size
                s = Image.new('RGB', (2 * w + 8, h), (255, 0, 0)); s.paste(a, (0, 0)); s.paste(b, (w + 8, 0)); s.save(name + '-side.png')
                d = ImageChops.difference(a, b); d.point(lambda v: min(255, v * 3)).save(name + '-difference.png')
                print(f'{o.theme} {view} {size} {w}x{h}: {100 * (np.asarray(d).max(2) > 24).mean():.1f} % of the points differ')
                for n, way, at, lo, hi in places(w, h, view == '2D'):
                    m = [edge(i, way, at, lo, hi) for i in (a, b)]
                    gap = abs(m[0] - m[1]) if None not in m else 99
                    worst = max(worst, gap if gap < 99 else 0)
                    print(f'   {n:28} LabSetup {m[0]}  ours {m[1]}' + ('' if gap <= 2 else '   <-- ' + ('not found' if gap == 99 else f'{gap} px')))
        print('largest gap:', worst, 'px')
    finally:
        for p in apps: p.kill()
