"""Spinning 3D bouquet made of code words. Run: py bouquet.py"""
import math, random, tkinter as tk
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageTk

W, H, FRAMES = 600, 780, 60
random.seed(7)
dots = []  # each dot: (x, y, z, color, letter). y points up.

def add(p, color, word):
    dots.append((*p, color, word[len(dots) % len(word)]))

def unit(v):
    n = math.sqrt(sum(a * a for a in v))
    return [a / n for a in v]

def cross(a, b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]

def lily(center, size):
    n = unit((center[0], center[1] + 60, center[2]))   # direction it faces
    u = unit(cross(n, (0.3, 0.1, 1)))
    v = cross(n, u)
    def place(r, side, a, lift):
        return [center[i] + (math.cos(a)*u[i] + math.sin(a)*v[i]) * r
                + (-math.sin(a)*u[i] + math.cos(a)*v[i]) * side
                + n[i] * lift for i in range(3)]
    for k in range(6):                                  # petals
        a = k * math.pi / 3
        for _ in range(170):
            t, s = random.random(), random.uniform(-1, 1)
            width = size * 0.3 * math.sin(math.pi * t)
            edge = abs(s) > 0.65 or t > 0.85
            shade = int(80 * t)
            color = (205, 225, 255) if edge else (30 + shade//2, 60 + shade, 170 + shade//2)
            add(place(t*size, s*width, a, size*0.5*t*t), color, "lily(){bloom}")
        for j in range(12):                             # stamens
            t = j / 11
            color = (225, 110, 20) if j > 9 else (225, 215, 140)
            add(place(t*size*0.45, 0, a + 0.5, size*0.6*t), color, "101010")

def rose(center, size):
    cx, cy, cz = center
    for ring in range(5):                       # layers of curved petals
        r = size * (0.22 + 0.19*ring)
        for k in range(4 + ring):
            start = k*2*math.pi/(4 + ring) + ring*0.7
            for _ in range(30 + ring*9):
                u, h = random.random(), random.random()
                a = start + u*1.7*math.pi*2/(4 + ring)
                rim = h > 0.82
                lift = 24 - ring*7 + h*14*math.sin(math.pi*u)
                color = (120, 170, 255) if rim else (25 + ring*9, 55 + ring*17 + int(h*30), 165 + ring*17)
                add((cx + r*math.cos(a)*(0.85 + 0.2*h), cy + lift, cz + r*math.sin(a)*(0.85 + 0.2*h)),
                    color, "rose()")

# flowers spread over a dome
for i in range(17):
    a, r = i * 2.4, 185 * math.sqrt((i + 0.5) / 17)
    spot = (r*math.cos(a), 205 - r*r/300, r*math.sin(a))
    if i % 2:
        rose(spot, 46)
    else:
        lily(spot, 74)

for _ in range(70):                                     # baby's breath
    a, r = random.uniform(0, 6.3), 205 * math.sqrt(random.uniform(0.15, 1))
    x, y, z = r*math.cos(a), 225 - r*r/300 + random.uniform(-10, 25), r*math.sin(a)
    for _ in range(9):
        add((x + random.uniform(-10, 10), y + random.uniform(-10, 10), z + random.uniform(-10, 10)),
            (245, 248, 255), "*+.")

for _ in range(900):                                    # leaves
    a, r = random.uniform(0, 6.3), 190 * math.sqrt(random.random())
    add((r*math.cos(a), 160 - r*r/300 + random.uniform(-30, 20), r*math.sin(a)),
        (40, random.randint(80, 130), 55), "leaf()")

for _ in range(8000):                                   # wrapping paper cone
    t, a = random.random() ** 0.7, random.uniform(0, 2*math.pi)
    r = 22 + 200*t + 8*t*math.sin(8*a)
    top = 35 * t**4 * math.sin(4*a)
    shade = int(25 * math.sin(8*a))
    add((r*math.cos(a), -220 + 300*t + top, r*math.sin(a)),
        (80 + shade, 120 + shade, 185 + shade), "paper[]-")

for _ in range(600):                                    # paper tail
    t, a = random.random(), random.uniform(0, 2*math.pi)
    r = 22 + 60*t
    add((r*math.cos(a), -220 - 80*t, r*math.sin(a)), (90, 130, 195), "paper[]-")

for _ in range(900):                                    # ribbon
    a = random.uniform(0, 2*math.pi)
    add((28*math.cos(a), -220 + random.uniform(-12, 12), 28*math.sin(a)),
        (215, 205, 210), "ribbon[]")
for side in (-1, 1):
    for _ in range(250):
        t = random.uniform(0, math.pi)
        x = side * 75 * math.sin(t)
        add((x, -220 + 30*math.sin(2*t) + random.uniform(-6, 6), 34),
            (230, 220, 225), "ribbon[]")
        add((side*random.uniform(8, 16) + side*t*9, -225 - t*27, 34),
            (230, 220, 225), "ribbon[]")

butterfly = []                      # two big upper wings, two small lower wings
for side in (-1, 1):
    for cx, cy, rx, ry, tilt, count in [(42, 16, 44, 24, 0.55, 420), (27, -18, 27, 17, -0.6, 220)]:
        for _ in range(count):
            a, r = random.uniform(0, 2*math.pi), math.sqrt(random.random())
            px, py = rx*r*math.cos(a), ry*r*math.sin(a)
            x = side * (cx + px*math.cos(tilt) - py*math.sin(tilt))
            y = cy + px*math.sin(tilt) + py*math.cos(tilt)
            color = (10, 30, 110) if r > 0.84 else (0, 150 + int(90*(1-r)), 255)
            butterfly.append((x, y, color, "morpho()"[len(butterfly) % 8]))
for i in range(60):                                     # body
    butterfly.append((random.uniform(-3, 3), -24 + i*0.8, (200, 225, 255), "|"))

font = ImageFont.load_default()
def fancy_font(size):
    for name in ("segoescb.ttf", "Gabriola.ttf", "segoesc.ttf", "BRUSHSCI.TTF"):
        try:
            return ImageFont.truetype(name, size)     # fonts that come with Windows
        except OSError:
            pass
    return ImageFont.load_default(size=size)

def make_title():
    layer = Image.new("RGBA", (W, 130), (0, 0, 0, 0))
    pen = ImageDraw.Draw(layer)
    font_ = fancy_font(56)
    pen.text((W/2, 65), "For you, Ela!", font=font_, anchor="mm", fill=(60, 140, 255, 255),
             stroke_width=4, stroke_fill=(60, 140, 255, 255))
    glow = layer.filter(ImageFilter.GaussianBlur(9))
    ImageDraw.Draw(glow).text((W/2, 65), "For you, Ela!", font=font_, anchor="mm",
                              fill=(240, 248, 255, 255), stroke_width=1, stroke_fill=(150, 200, 255, 255))
    return glow

title = make_title()

def flying(t, wings):
    """t: -1 = not here yet, 0 = off-screen left, 1 = landed. wings: 1 open, near 0 closed."""
    if t < 0:
        return []
    def path(u):   # smooth curve: in from the left, swoop up, settle down on top
        points = [(-420, 40), (-230, 330), (-60, 380), (0, 262)]
        weights = [(1-u)**3, 3*u*(1-u)**2, 3*u*u*(1-u), u**3]
        return [sum(k*p[i] for k, p in zip(weights, points)) for i in (0, 1)]
    u = 1 - (1-t)**1.7                       # slows down before landing
    x0, y0 = path(u)
    flutter = (1 - t) * min(1, t*6)          # uneven, bouncy flight that calms down
    x0 += 14*flutter*math.sin(t*23)
    y0 += 24*flutter*math.sin(t*41) + 14*flutter*(0.6 - wings)
    tilt = -0.55 * (1 - t)                   # leans toward where it is going
    size = 0.7 + 0.3*t                       # looks bigger as it comes closer
    c, sn = math.cos(tilt), math.sin(tilt)
    out = []
    for x, y, color, ch in butterfly:
        if ch != "|":                        # fold the wings, tips lift as they close
            x, y = x*(0.15 + 0.85*wings), y + abs(x)*0.75*(1 - wings)
        out.append((x0 + (x*c - y*sn)*size, y0 + (x*sn + y*c)*size, color, ch))
    return out

def render(angle, grow=1.0, t=1.0, wings=1.0, fade=1.0):
    img = Image.new("RGB", (W, H), "black")
    pen = ImageDraw.Draw(img)
    c, s = math.cos(angle), math.sin(angle)
    turned = []
    top = -310 + 640*grow                      # show only dots below this height
    shown = [d for d in dots if d[1] <= top]
    for x, y, z, color, ch in shown:
        rx, rz = x*c + z*s, -x*s + z*c
        turned.append((rz + y*0.45, rx, y - rz*0.45, color, ch))   # view from above
    for x, y, color, ch in flying(t, wings):     # always drawn in front
        turned.append((1000, x, y, color, ch))
    for depth, x, y, color, ch in sorted(turned, key=lambda d: d[0]):
        light = 1.0 if depth == 1000 else max(0.45, min(1.15, 0.8 + depth/600))    # far side is darker
        px, py = W/2 + x*0.93, H/2 + 75 - y*0.93
        fill = tuple(min(255, int(v*light)) for v in color)
        pen.rectangle((px-3, py-3, px+3, py+3), fill=fill)
        pen.text((px-3, py-6), ch, font=font,
                 fill=tuple(min(255, v+55) for v in fill))
    faded = title.copy()
    faded.putalpha(title.getchannel("A").point(lambda v: int(v*fade)))
    img.paste(faded, (0, 0), faded)
    return img

def main():
    root = tk.Tk()
    root.title("My Bouquet")
    root.configure(bg="black")
    scale = min(1.0, (root.winfo_screenheight() - 120) / H)   # fit your screen
    w, h = int(W*scale), int(H*scale)
    canvas = tk.Canvas(root, width=w, height=h, bg="black", highlightthickness=0)
    canvas.pack(expand=True)
    root.geometry(f"{w}x{h}+{(root.winfo_screenwidth() - w)//2}+10")
    message = canvas.create_text(w//2, h//2, fill="white", font=("Segoe UI", 16))

    def photo(img):
        return ImageTk.PhotoImage(img.resize((w, h), Image.LANCZOS))

    intro, loop = [], []
    GROW, FLY = 80, 75
    beat = [1.0, 0.75, 0.35, 0.12, 0.45, 0.85]          # one quick wingbeat
    rest = [1, 1, 1, 1, 1, 1, .92, .75, .5, .3, .2, .3, .5, .75, .92, 1, 1, 1, 1, 1]
    total = GROW + FLY + FRAMES
    for i in range(total):                   # prepare all frames first
        angle = 2*math.pi*i/FRAMES
        if i < GROW:                         # fade in and grow upward
            intro.append(photo(render(angle, max(0, min(1, (i-12)/68)), -1,
                                      fade=min(1, i/25))))
        elif i < GROW + FLY:                 # butterfly flies in and lands
            t = (i - GROW) / (FLY - 1)
            wings = beat[i % len(beat)] if t < 0.93 else 1.0
            intro.append(photo(render(angle, t=t, wings=wings)))
        else:                                # resting, slowly moving its wings
            loop.append(photo(render(angle, wings=rest[(i-GROW-FLY) % len(rest)])))
        canvas.itemconfig(message, text=f"Preparing your gift... {(i+1)*100//total}%")
        root.update()

    canvas.itemconfig(message, text="\u2661 Click to open your gift \u2661")
    picture = canvas.create_image(0, 0, anchor="nw")

    flakes = []
    for _ in range(110):                     # white glitter snow
        x, y, size = random.uniform(0, w), random.uniform(-h, 0), random.choice([1, 1, 2, 2, 3])
        item = canvas.create_oval(x, y, x+size, y+size, fill="white", outline="")
        flakes.append((item, size))

    frame = None                             # None = not opened yet

    def open_gift(event=None):               # click again to replay
        nonlocal frame
        frame = 0
        canvas.itemconfig(message, text="")

    def tick():
        nonlocal frame
        if frame is not None:
            img = intro[frame] if frame < len(intro) else loop[(frame - len(intro)) % FRAMES]
            canvas.itemconfig(picture, image=img)
            frame += 1
            for item, size in flakes:
                canvas.move(item, random.uniform(-0.8, 0.8), size*1.4)
                x, y = canvas.coords(item)[:2]
                if y > h:
                    canvas.move(item, random.uniform(0, w) - x, -h - 5)
                twinkle = random.random() < 0.06
                canvas.itemconfig(item, fill="#8fd3ff" if twinkle else "white")
                canvas.tag_raise(item)
        root.after(70, tick)

    canvas.bind("<Button-1>", open_gift)
    tick()
    root.mainloop()

if __name__ == "__main__":
    main()