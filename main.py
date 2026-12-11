#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M. -- v2
Angle: midnight ghost storytelling. Leftover foods sit in a clear circle
inside the fridge, facing inward around a small candle in a jar lid.
A milk carton tells the story, flashlight under its chin; the others
lean in, trembling. No meeting, no interrogation, no screen, no threat.
Stdlib only. Deterministic. Output: entry.png 1024x1024.
"""
import os, math, zlib, struct, binascii

W = H = 1024
px = bytearray(W * H * 3)

def clamp(v): return 0 if v < 0 else 255 if v > 255 else int(v)

def blend(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i+1], px[i+2] = c[0], c[1], c[2]
        else:
            px[i]   = clamp(px[i]   * (1-a) + c[0] * a)
            px[i+1] = clamp(px[i+1] * (1-a) + c[1] * a)
            px[i+2] = clamp(px[i+2] * (1-a) + c[2] * a)

def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(max(0,int(y0)), min(H,int(y1))):
        for x in range(max(0,int(x0)), min(W,int(x1))):
            blend(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(max(0,int(cy-ry)), min(H,int(cy+ry)+1)):
        t = (y-cy)/ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1-t*t)
        for x in range(max(0,int(cx-dx)), min(W,int(cx+dx)+1)):
            blend(x, y, c, a)

def circle(cx, cy, r, c, a=1.0): ellipse(cx, cy, r, r, c, a)

def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0,int(min(ys))), min(H,int(max(ys))+1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(max(0,int(nodes[i])), min(W,int(nodes[i+1])+1)):
                blend(x, y, c, a)

def line(x0, y0, x1, y1, c, w=4, a=1.0):
    steps = max(2, int(math.hypot(x1-x0, y1-y0)*2))
    for s in range(steps+1):
        t = s/steps
        circle(x0+(x1-x0)*t, y0+(y1-y0)*t, w/2, c, a)

def arc(cx, cy, r, a0, a1, c, w=4, alpha=1.0):
    steps = 60
    prev = None
    for s in range(steps+1):
        t = a0 + (a1-a0)*s/steps
        p = (cx + r*math.cos(t), cy + r*math.sin(t))
        if prev: line(prev[0], prev[1], p[0], p[1], c, w, alpha)
        prev = p

def rrect(x0, y0, x1, y1, r, c, a=1.0):
    rect(x0+r, y0, x1-r, y1, c, a); rect(x0, y0+r, x1, y1-r, c, a)
    for cx, cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]:
        circle(cx, cy, r, c, a)

def outline_ellipse(cx, cy, rx, ry, c, w=5, a=1.0):
    steps = 90; prev = None
    for s in range(steps+1):
        t = 2*math.pi*s/steps
        p = (cx+rx*math.cos(t), cy+ry*math.sin(t))
        if prev: line(prev[0], prev[1], p[0], p[1], c, w, a)
        prev = p

# ---------- tiny 5x7 font (uppercase) ----------
FONT = {
'A':["01110","10001","10001","11111","10001","10001","10001"],
'B':["11110","10001","10001","11110","10001","10001","11110"],
'C':["01110","10001","10000","10000","10000","10001","01110"],
'D':["11100","10010","10001","10001","10001","10010","11100"],
'E':["11111","10000","10000","11110","10000","10000","11111"],
'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01110","10001","10000","10111","10001","10001","01111"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["01110","00100","00100","00100","00100","00100","01110"],
'J':["00111","00010","00010","00010","00010","10010","01100"],
'K':["10001","10010","10100","11000","10100","10010","10001"],
'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],
'N':["10001","11001","10101","10011","10001","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],
'P':["11110","10001","10001","11110","10000","10000","10000"],
'Q':["01110","10001","10001","10001","10101","10010","01101"],
'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],
'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'V':["10001","10001","10001","10001","10001","01010","00100"],
'W':["10001","10001","10001","10101","10101","11011","10001"],
'X':["10001","01010","00100","00100","00100","01010","10001"],
'Y':["10001","10001","01010","00100","00100","00100","00100"],
'Z':["11111","00001","00010","00100","01000","10000","11111"],
'0':["01110","10001","10011","10101","11001","10001","01110"],
'1':["00100","01100","00100","00100","00100","00100","01110"],
'2':["01110","10001","00001","00110","01000","10000","11111"],
'3':["11111","00010","00100","00010","00001","10001","01110"],
'4':["00010","00110","01010","10010","11111","00010","00010"],
'5':["11111","10000","11110","00001","00001","10001","01110"],
'6':["00110","01000","10000","11110","10001","10001","01110"],
'7':["11111","00001","00010","00100","01000","01000","01000"],
'8':["01110","10001","10001","01110","10001","10001","01110"],
'9':["01110","10001","10001","01111","00001","00010","01100"],
'.':["00000","00000","00000","00000","00000","01100","01100"],
':':["00000","01100","01100","00000","01100","01100","00000"],
"'":["00100","00100","01000","00000","00000","00000","00000"],
' ':["00000"]*7,
}
def text(s, cx, y, scale, c):
    w = len(s)*(6*scale)-scale
    x = cx - w//2
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x+gx*scale, y+gy*scale, x+(gx+1)*scale, y+(gy+1)*scale, c)
        x += 6*scale
    return w

INK = (18, 22, 38)
CREAM = (255, 243, 214)

def face(cx, cy, s, look_x, look_y, scared=True, skin_dark=False):
    """Wide eyes looking toward (look direction), small o mouth."""
    for side in (-1, 1):
        ex = cx + side*22*s
        ellipse(ex, cy, 15*s, 18*s, (255,255,255))
        outline_ellipse(ex, cy, 15*s, 18*s, (120,140,165), max(2,3*s), 0.8)
        circle(ex + look_x*6*s, cy + look_y*6*s, 6.5*s, INK)
        circle(ex + look_x*6*s + 2*s, cy + look_y*6*s - 2*s, 2*s, (255,255,255))
    # raised brows
    line(cx-36*s, cy-20*s, cx-10*s, cy-32*s, INK, max(3,5*s))
    line(cx+36*s, cy-20*s, cx+10*s, cy-32*s, INK, max(3,5*s))
    if scared:
        ellipse(cx, cy+34*s, 9*s, 12*s, INK)
        ellipse(cx, cy+38*s, 5*s, 6*s, (150,60,70))
    else:
        arc(cx, cy+22*s, 16*s, 0.3, math.pi-0.3, INK, max(3,5*s))

def tremble(cx, cy, r):
    for side in (-1, 1):
        for k in range(2):
            rr = r + k*14
            a0 = -0.7 if side > 0 else math.pi-0.7
            arc(cx, cy, rr, a0, a0+1.4, (170,220,255), 4, 0.55)

def shadow(cx, cy, rx):
    ellipse(cx, cy, rx, rx*0.22, (4,8,20), 0.45)

# ================= background: fridge interior at night =================
# vertical gradient, cold blue
for y in range(H):
    t = y/H
    c = (clamp(16+10*t), clamp(34+14*t), clamp(64+22*t))
    rect(0, y, W, y+1, c)
# back wall panel + side walls (fridge cavity)
rect(90, 70, 934, 820, (28, 58, 96))
poly([(0,0),(90,70),(90,820),(0,1024)], (14,32,58))
poly([(1024,0),(934,70),(934,820),(1024,1024)], (12,28,52))
rect(0, 0, W, 46, (10,22,44))
# faint shelf lines on back wall + jars silhouettes far back (depth, dim)
for sy in (250, 430):
    rect(110, sy, 914, sy+8, (52,92,134), 0.7)
for jx, jw, jh, jc in [(150,54,90,(40,80,110)),(880,50,80,(36,72,104)),(820,44,64,(44,84,112))]:
    rrect(jx, 250-jh, jx+jw, 250, 10, jc, 0.55)
# cold light strip at top, dim (fridge light almost asleep)
rrect(400, 84, 624, 104, 10, (150,200,235), 0.5)
ellipse(512, 150, 300, 70, (120,180,230), 0.10)
# floor / bottom shelf surface
poly([(90,820),(934,820),(1024,1024),(0,1024)], (22,48,82))
rect(90, 812, 934, 824, (70,120,165), 0.8)
# frost specks (deterministic pseudo-random)
seed = 7
for _ in range(260):
    seed = (seed*1103515245 + 12345) % (2**31)
    x = 100 + seed % 824
    seed = (seed*1103515245 + 12345) % (2**31)
    y = 80 + seed % 720
    blend(x, y, (190,225,255), 0.35); blend(x+1, y, (190,225,255), 0.2)

# ================= clock: 3:00 =================
cx, cy, r = 862, 168, 62
circle(cx, cy, r+8, (10,20,40))
circle(cx, cy, r, (238,244,250))
for k in range(12):
    a = k*math.pi/6
    line(cx+math.sin(a)*(r-14), cy-math.cos(a)*(r-14),
         cx+math.sin(a)*(r-5), cy-math.cos(a)*(r-5), INK, 4)
line(cx, cy, cx+34, cy, INK, 9)          # hour hand -> 3
line(cx, cy, cx, cy-46, INK, 6)          # minute hand -> 12
circle(cx, cy, 7, (200,60,60))
text("3:00", cx, cy+r+18, 5, (190,225,255))

# ================= candle glow (center of circle) =================
GX, GY = 512, 676
for rr, aa in [(430,0.05),(340,0.06),(255,0.08),(180,0.10),(120,0.13)]:
    ellipse(GX, GY, rr, rr*0.62, (255,176,72), aa)
ellipse(GX, GY+38, 360, 92, (255,150,60), 0.10)   # warm pool on floor
ellipse(512, 672, 400, 152, (74,44,78), 0.9)       # blanket they sit on
for gy in range(520, 830, 38):                      # checker weave = floor rug
    for gx in range(112, 920, 38):
        if ((gx//38)+(gy//38)) % 2 == 0:
            for yy in range(gy, gy+38):
                for xx in range(gx, gx+38):
                    if ((xx-512)/400)**2 + ((yy-672)/152)**2 < 0.97:
                        blend(xx, yy, (150,84,110), 0.35)
ellipse(512, 672, 400, 152, (255,170,90), 0.08)
outline_ellipse(512, 672, 400, 152, (214,140,110), 6, 0.85)

# ================= storyteller: milk carton, back-center =================
# sits at top of the circle, facing inward (toward viewer/candle)
MX, MY = 512, 428
shadow(MX, 560, 105)
# gesturing arms (behind body edges)
line(MX-78, MY+40, MX-150, MY-6, (240,240,235), 20)
line(MX+78, MY+40, MX+152, MY-22, (240,240,235), 20)
circle(MX-154, MY-8, 15, (240,240,235)); circle(MX+156, MY-24, 15, (240,240,235))
# carton body
rrect(MX-82, MY-58, MX+82, MY+108, 14, (246,248,250))
poly([(MX-82,MY-58),(MX+82,MY-58),(MX+40,MY-128),(MX-40,MY-128)], (226,236,244))
rect(MX-40, MY-142, MX+40, MY-126, (200,60,60))            # folded top seal
poly([(MX-82,MY-58),(MX-40,MY-128),(MX-40,MY-58)], (210,224,236))
# label band
rect(MX-82, MY+52, MX+82, MY+108, (64,130,200))
text("MILK", MX, MY+66, 5, (255,255,255))
# flashlight under chin + uplight cone onto face
poly([(MX-22,MY+44),(MX+22,MY+44),(MX+52,MY-50),(MX-52,MY-50)], (255,224,130), 0.26)
face(MX, MY-6, 1.15, 0, 0.25, scared=False)
# spooky grin instead of o-mouth: redraw mouth area
rect(MX-48, MY-46, MX+48, MY-24, (252,244,224))  # clear worried brows
line(MX-42, MY-42, MX-12, MY-29, INK, 7)   # spooky storyteller brows
line(MX+42, MY-40, MX+12, MY-28, INK, 7)
ellipse(MX, MY+32, 34, 19, (246,248,250))
poly([(MX-30,MY+24),(MX+30,MY+24),(MX+18,MY+48),(MX-18,MY+48)], (90,30,44))
for tx in (-20, 20):                        # fangs
    poly([(MX+tx-6,MY+24),(MX+tx+6,MY+24),(MX+tx,MY+42)], (255,255,255))
arc(MX, MY+18, 32, 0.2, math.pi-0.2, INK, 6)
# flashlight body held below chin
poly([(MX-20,MY+64),(MX+20,MY+64),(MX+13,MY+46),(MX-13,MY+46)], (40,44,58))
rect(MX-13, MY+64, MX+13, MY+98, (220,70,60))
ellipse(MX, MY+52, 15, 9, (255,240,170))

# ================= speech bubble =================
BX0, BY0, BX1, BY1 = 104, 88, 706, 208
rrect(BX0, BY0, BX1, BY1, 34, CREAM)
poly([(438,BY1-6),(492,BY1-6),(512,272)], CREAM)   # tail toward storyteller
text("...AND THEN", (BX0+BX1)//2, BY0+24, 5, INK)
text("THE DOOR OPENED.", (BX0+BX1)//2, BY0+72, 5, INK)

# ================= listeners around the circle =================
# positions on an ellipse around the candle, all facing inward.
# back/side listeners show scared faces looking at the storyteller/candle;
# front listeners are seen from behind (silhouettes) -> reads as a circle.
def cheese(cx, cy, s, lx, ly):
    shadow(cx, cy+78*s, 78*s)
    poly([(cx-84*s,cy+72*s),(cx+84*s,cy+72*s),(cx+84*s,cy-58*s)], (250,196,64))
    poly([(cx-84*s,cy+72*s),(cx+84*s,cy+72*s),(cx+84*s,cy+40*s),(cx-30*s,cy+40*s)], (232,168,44))
    for hx, hy, hr in [(-38,44,15),(34,54,12),(58,-6,11),(6,18,9)]:
        circle(cx+hx*s, cy+hy*s, hr*s, (222,152,36))
    face(cx+22*s, cy+6*s, 0.92*s, lx, ly)

def egg(cx, cy, s, lx, ly):
    shadow(cx, cy+84*s, 62*s)
    ellipse(cx, cy, 62*s, 82*s, (252,250,244))
    ellipse(cx-18*s, cy-34*s, 20*s, 30*s, (255,255,255), 0.8)
    # crack line on top
    pts = [(cx-34*s,cy-58*s),(cx-16*s,cy-44*s),(cx-2*s,cy-60*s),(cx+14*s,cy-46*s),(cx+30*s,cy-58*s)]
    for i in range(len(pts)-1): line(*pts[i], *pts[i+1], (190,180,160), 4)
    face(cx, cy+8*s, 0.95*s, lx, ly)
    ellipse(cx-40*s, cy+34*s, 12*s, 8*s, (250,170,170), 0.8)
    ellipse(cx+40*s, cy+34*s, 12*s, 8*s, (250,170,170), 0.8)

def ketchup(cx, cy, s, lx, ly):
    shadow(cx, cy+96*s, 56*s)
    rrect(cx-46*s, cy-30*s, cx+46*s, cy+96*s, 20*s, (214,48,44))
    poly([(cx-46*s,cy-28*s),(cx+46*s,cy-28*s),(cx+18*s,cy-74*s),(cx-18*s,cy-74*s)], (196,38,36))
    rect(cx-18*s, cy-98*s, cx+18*s, cy-72*s, (246,246,246))
    rrect(cx-34*s, cy+30*s, cx+34*s, cy+82*s, 8*s, CREAM)
    circle(cx, cy+56*s, 16*s, (214,48,44))
    poly([(cx-10*s,cy+44*s),(cx+10*s,cy+44*s),(cx,cy+34*s)], (52,150,80))
    face(cx, cy-2*s, 0.85*s, lx, ly)

def pickle_jar(cx, cy, s, lx, ly):
    shadow(cx, cy+96*s, 64*s)
    rrect(cx-58*s, cy-66*s, cx+58*s, cy+96*s, 16*s, (120,190,120), 0.92)
    for pxo in (-32, 0, 32):
        rrect(cx+(pxo-13)*s, cy-30*s, cx+(pxo+13)*s, cy+86*s, 12*s, (58,140,66))
        for dy in (-6, 26, 58):
            circle(cx+pxo*s, cy+dy*s, 4*s, (150,210,140))
    rect(cx-62*s, cy-92*s, cx+62*s, cy-64*s, (214,170,60))
    for gx in range(-52, 56, 16):
        line(cx+gx*s, cy-92*s, cx+gx*s, cy-64*s, (180,140,44), 4)
    ellipse(cx-30*s, cy+10*s, 10*s, 52*s, (255,255,255), 0.28)  # glass shine
    face(cx, cy+2*s, 0.9*s, lx, ly)

def soda_can(cx, cy, s, lx, ly):
    shadow(cx, cy+92*s, 54*s)
    rrect(cx-46*s, cy-84*s, cx+46*s, cy+92*s, 14*s, (36,168,178))
    ellipse(cx, cy-84*s, 46*s, 13*s, (205,215,220))
    ellipse(cx, cy-84*s, 26*s, 7*s, (165,178,186))
    poly([(cx-46*s,cy+6*s),(cx+46*s,cy-26*s),(cx+46*s,cy+22*s),(cx-46*s,cy+54*s)], (250,214,80))
    face(cx, cy-34*s, 0.85*s, lx, ly)

def jam_jar(cx, cy, s, lx, ly):
    shadow(cx, cy+82*s, 62*s)
    rrect(cx-56*s, cy-46*s, cx+56*s, cy+82*s, 18*s, (150,52,110))
    ellipse(cx-26*s, cy+16*s, 11*s, 42*s, (255,255,255), 0.25)
    # checkered lid
    rect(cx-60*s, cy-76*s, cx+60*s, cy-44*s, (240,240,240))
    for gx in range(-60, 60, 20):
        for gy in (-76, -60):
            if ((gx//20) + (gy//16)) % 2 == 0:
                rect(cx+gx*s, cy+gy*s, cx+(gx+20)*s, cy+(gy+16)*s, (210,60,70))
    rrect(cx-36*s, cy+34*s, cx+36*s, cy+72*s, 8*s, CREAM)
    circle(cx, cy+53*s, 13*s, (190,50,90))
    face(cx, cy-6*s, 0.9*s, lx, ly)

# side / back listeners (faces visible, eyes toward center/storyteller)
cheese(258, 512, 1.0, 0.9, -0.2);        tremble(258, 512, 105)
poly([(196,448),(208,472),(184,472)], (150,215,255)); circle(196, 472, 12, (150,215,255))
egg(766, 506, 1.0, -0.9, -0.2);          tremble(766, 506, 92)
poly([(838,438),(850,462),(826,462)], (150,215,255)); circle(838, 462, 12, (150,215,255))
ketchup(168, 656, 0.98, 1.0, -0.35);     tremble(168, 656, 88)
pickle_jar(858, 650, 0.98, -1.0, -0.35); tremble(858, 650, 92)
soda_can(286, 718, 0.92, 0.85, -0.6)
jam_jar(740, 720, 0.92, -0.85, -0.6)

# ================= candle in a jar lid (center) =================
shadow(GX, GY+66, 86)
ellipse(GX, GY+52, 88, 26, (150,158,168))            # jar lid
ellipse(GX, GY+46, 88, 26, (196,204,214))
ellipse(GX, GY+46, 70, 19, (120,128,140))
for k in range(13):
    a = math.pi*(0.08+0.84*k/12)
    line(GX+math.cos(a)*84, GY+50+math.sin(a)*22, GX+math.cos(a)*84, GY+58+math.sin(a)*22, (110,118,130), 4)
rrect(GX-26, GY-34, GX+26, GY+48, 8, (250,240,220))  # candle stub
ellipse(GX, GY-34, 26, 9, (255,248,232))
for dx, dl in [(-18, 26), (14, 38), (24, 18)]:       # wax drips
    rrect(GX+dx-6, GY-32, GX+dx+6, GY-32+dl, 6, (255,248,232))
line(GX, GY-34, GX, GY-50, INK, 4)                   # wick
# flame (layered teardrops)
poly([(GX,GY-118),(GX+22,GY-72),(GX+13,GY-46),(GX-13,GY-46),(GX-22,GY-72)], (255,140,40), 0.9)
poly([(GX,GY-100),(GX+14,GY-68),(GX+8,GY-48),(GX-8,GY-48),(GX-14,GY-68)], (255,196,64))
poly([(GX,GY-80),(GX+7,GY-60),(GX-7,GY-60)], (255,240,180))
circle(GX, GY-64, 46, (255,190,90), 0.16)

# ================= front listeners, backs to viewer =================
def carrot_back(cx, cy, s):
    shadow(cx, cy+128*s, 70*s)
    # green tops
    for dx, tilt in [(-30,-26),(0,0),(30,26)]:
        poly([(cx+dx*s-13*s,cy-58*s),(cx+dx*s+13*s,cy-58*s),(cx+(dx+tilt)*s,cy-138*s)], (52,160,80))
    poly([(cx-58*s,cy-56*s),(cx+58*s,cy-56*s),(cx,cy+132*s)], (244,124,40))
    for dy, hw in [(-6,44),(38,32),(78,20)]:
        line(cx-hw*s, cy+dy*s, cx+hw*s, cy+(dy+8)*s, (206,92,28), 6)
    # little arms hugging self (scared, from behind)
    arc(cx-44*s, cy+16*s, 22*s, 2.8, 5.0, (206,92,28), 12*s)
    arc(cx+44*s, cy+16*s, 22*s, -1.9, 0.35, (206,92,28), 12*s)
    tremble(cx, cy, 96*s)

def broccoli_back(cx, cy, s):
    shadow(cx, cy+118*s, 82*s)
    poly([(cx-26*s,cy+118*s),(cx+26*s,cy+118*s),(cx+16*s,cy+6*s),(cx-16*s,cy+6*s)], (140,196,110))
    line(cx, cy+30*s, cx-52*s, cy-16*s, (110,176,90), 20*s)
    line(cx, cy+30*s, cx+52*s, cy-16*s, (110,176,90), 20*s)
    for dx, dy, rr in [(-58,-28,44),(0,-56,54),(58,-28,44),(-30,-64,40),(32,-64,40),(0,-18,46)]:
        circle(cx+dx*s, cy+dy*s, rr*s, (46,140,74))
    for dx, dy, rr in [(-40,-46,16),(18,-78,15),(52,-40,14),(-8,-30,13)]:
        circle(cx+dx*s, cy+dy*s, rr*s, (70,172,96))
    tremble(cx, cy-10*s, 112*s)

carrot_back(330, 872, 0.95)
broccoli_back(696, 872, 0.95)

# vignette (dark corners)
for y in range(H):
    for x in range(0, W, 4):
        d = math.hypot(x-512, y-540)/760
        if d > 0.72:
            a = min(0.5, (d-0.72)*0.9)
            for xx in range(x, min(W, x+4)):
                blend(xx, y, (2,4,14), a)

# ================= write PNG =================
def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", binascii.crc32(tag+data) & 0xffffffff))

raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += px[y*W*3:(y+1)*W*3]
png = (b"\x89PNG\r\n\x1a\n" +
       chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
       chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
       chunk(b"IEND", b""))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.getcwd()
os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, "entry.png")
with open(out, "wb") as f:
    f.write(png)
print(out, len(png))
