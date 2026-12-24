"""A dotted Christmas scene with a penguin who brings a letter. Run: py christmas.py"""
import math, random, tkinter as tk
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageTk

W, H = 1000, 740
FLOOR, CX = 625, 500                 # where the tree stands on screen
GROW, GIFTS, SPIN = 55, 35, 120      # animation frames
TITLE = "Merry Christmas!"
BODY = ("Merry Christmas po! Thank you for being a good friend. I hope you enjoy "
        "this special day ha and keep smiling even though my words can't define "
        "how beautiful you are. Always take care of yourself, and remember that "
        "you are appreciated!")
random.seed(12)

def font(size, names=("segoesc.ttf", "Gabriola.ttf", "BRUSHSCI.TTF")):
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)

title_layer = Image.new("RGBA", (800, 120), (0, 0, 0, 0))
_pen = ImageDraw.Draw(title_layer)
_pen.text((400, 58), TITLE, font=font(58, ("segoescb.ttf", "Gabriola.ttf")), anchor="mm",
          fill=(220, 30, 45, 255), stroke_width=4, stroke_fill=(220, 30, 45, 255))
title_layer = title_layer.filter(ImageFilter.GaussianBlur(9))
ImageDraw.Draw(title_layer).text(
    (400, 58), TITLE, font=font(58, ("segoescb.ttf", "Gabriola.ttf")), anchor="mm",
    fill=(255, 236, 180, 255), stroke_width=2, stroke_fill=(170, 20, 35, 255))

def star(pen, x, y, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        k = r if i % 2 == 0 else r * 0.45
        pts.append((x + k * math.cos(a), y + k * math.sin(a)))
    pen.polygon(pts, fill=fill)

def wrap(pen, text, f, width, indent):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word) if line else word
        room = width - (indent if not lines else 0)
        if pen.textlength(trial, font=f) > room and line:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]

def letter_layout():
    """Where every line of the letter goes: (x, y, text, font)."""
    pen = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    size = 28
    while True:
        f = font(size)
        lines = wrap(pen, BODY, f, 450, 40)
        step = int(size * 1.6)
        if len(lines) * step <= 330 or size <= 14:
            break
        size -= 1
    date = "December 25, 2026"
    out = [(625 - pen.textlength(date, font=font(22)), 100, date, font(22)),
           (175, 138, "To Ela,", font(34))]
    y = 198
    for i, line in enumerate(lines):
        out.append((215 if i == 0 else 175, y, line, f))
        y += step
    close = max(y + 15, 545)
    out.append((440, close + 25, "From Jie", font(36)))
    return out

# ---------------- everything is made of dots: (x, y, z, color, size) ----------------
def rnd():
    return random.uniform(0, 2 * math.pi)

def radius(h):                                   # h: 0 bottom to 1 top
    return 190 * (1 - h) * (1.08 - 0.22 * ((h * 6) % 1)) + 6

def height(h):
    return 40 + h * 440

tree, lights, floor = [], [], []
for _ in range(11000):                           # green needles
    h, a, d = 1 - math.sqrt(random.random()), rnd(), random.uniform(.55, 1) ** .5
    r, g = radius(h) * d, random.randint(55, 125)
    color = (15, g, int(g * .55))
    if random.random() < .07:
        color = (200, 235, 225)                  # frost
    tree.append((r*math.cos(a), height(h) - 16*d*d, r*math.sin(a), color, 1.6))
for turns, shift, color in [(5.5, 0, (225, 180, 70)), (4, 2.4, (170, 60, 70))]:   # garlands
    for i in range(650):
        h = i / 660
        a = h * 2 * math.pi * turns + shift
        r = radius(h) * 1.02
        tree.append((r*math.cos(a), height(h) - 14 + random.uniform(-2, 2), r*math.sin(a), color, 1.6))
PALETTE = [(255, 85, 110), (255, 205, 70), (95, 170, 255), (190, 130, 255), (90, 235, 215)]
for i in range(95):                              # little flower-like ornaments
    h, a = 1 - math.sqrt(random.uniform(.004, 1)), i * 2.4
    r, color = radius(h) * 1.03, PALETTE[i % 5]
    for k in range(6):
        t = k * math.pi / 3
        x, y = r*math.cos(a) - 7*math.cos(t)*math.sin(a), height(h) - 14 + 7*math.sin(t)
        lights.append((x, y, r*math.sin(a) + 7*math.cos(t)*math.cos(a), color, 2.4, i % 10))
for _ in range(1700):                            # snowy ground
    a, r = rnd(), 320 * math.sqrt(random.random())
    v = random.randint(150, 255)
    floor.append((r*math.cos(a), 0, r*math.sin(a), (v, v, 255), random.choice([1, 1.4, 2])))

boxes = []
COLORS = [(120, 55, 160), (45, 80, 180), (185, 45, 110), (20, 135, 130), (195, 145, 35), (170, 35, 45)]
for i in range(10):                              # ring of gift boxes
    a = i * 2 * math.pi / 10 + random.uniform(-.1, .1)
    ring, half = random.uniform(215, 265), random.uniform(25, 36)
    bx, bz, paper, dots = ring*math.cos(a), ring*math.sin(a), COLORS[i % 6], []
    steps = int(half * 2 / 3.6)
    for face in range(5):                        # 4 sides and the top
        for p in range(steps + 1):
            for q in range(steps + 1):
                u, v = -1 + 2*p/steps, -1 + 2*q/steps
                gold = abs(u) < .18 or (abs(v) < .18)
                color = (235, 190, 65) if gold else paper
                k = 1 + random.uniform(-.12, .12)
                color = tuple(min(255, int(c*k)) for c in color)
                if face == 4:
                    x, y, z, n = u*half, 2*half, v*half, None
                else:
                    n = face * math.pi / 2
                    x = half*math.cos(n) - u*half*math.sin(n)
                    z = half*math.sin(n) + u*half*math.cos(n)
                    y = half + v*half
                    color = tuple(int(c * (.95 if face % 2 else .75)) for c in color)
                dots.append((bx + x, y, bz + z, color, n))
    for _ in range(90):                          # bow on top
        t, side = rnd(), random.choice([-1, 1])
        dots.append((bx + side*(11 + 11*math.cos(t)), 2*half + 7 + 7*math.sin(t), bz, (255, 215, 90), None))
    boxes.append(dots)

stars = [(random.randrange(W), random.randrange(H - 150), random.randrange(70, 220)) for _ in range(230)]
moon = [(920 + r*math.cos(a), 85 + r*math.sin(a), math.hypot(r*math.cos(a)-14, r*math.sin(a)+8) < 13
         or math.hypot(r*math.cos(a)+18, r*math.sin(a)-16) < 9)
        for a, r in ((rnd(), 52*math.sqrt(random.random())) for _ in range(2000))]

sky = Image.new("RGB", (W, H))
_p = ImageDraw.Draw(sky)
for y in range(H):
    k = y / H
    _p.line((0, y, W, y), fill=(int(3 + 7*k), int(7 + 14*k), int(18 + 28*k)))
_halo = Image.new("RGB", (W, H))
ImageDraw.Draw(_halo).ellipse((840, 5, 1000, 165), fill=(90, 95, 115))
sky = ImageChops.screen(sky, _halo.filter(ImageFilter.GaussianBlur(35)))
_p = ImageDraw.Draw(sky)
for x, y, v in stars:
    _p.point((x, y), fill=(v, v, v))
for x, y, crater in moon:
    _p.ellipse((x-1.5, y-1.5, x+1.5, y+1.5), fill=(165, 165, 155) if crater else (245, 242, 220))

def render_scene(angle, grow=1.0, gifts=1.0, tick=0):
    img, glow = sky.copy(), Image.new("RGB", (W, H))
    pen, gpen = ImageDraw.Draw(img), ImageDraw.Draw(glow)
    c, s = math.cos(angle), math.sin(angle)
    items = []                                   # (depth, screen x, screen y, color, size)

    def put(x, y, z, color, size):
        rx, rz = x*c + z*s, -x*s + z*c
        items.append((rz, CX + rx, FLOOR - y + rz*.3, color, size))

    for x, y, z, color, size in floor:
        put(x, y, z, color, size)
    limit = height(grow) + 2
    for x, y, z, color, size in tree:
        if y <= limit and grow > 0:
            put(x, y, z, color, size)
    for x, y, z, color, size, phase in lights:
        if y <= limit and grow > 0:
            bright = (tick + phase) % 10 >= 3
            put(x, y, z, color if bright else tuple(v//2 for v in color), size)
    for i, dots in enumerate(boxes):             # each box drops in, one after another
        g = max(0, min(1, gifts*2.2 - i*.12))
        if g <= 0:
            continue
        drop = (1 - g) ** 2 * 420
        for x, y, z, color, n in dots:
            if n is not None and math.sin(n) * c - math.cos(n) * s < 0:
                continue                         # this side faces away
            put(x, y + drop, z, color, 2.1)

    for rz, px, py, color, size in sorted(items, key=lambda i: i[0]):
        k = max(.55, min(1.1, .85 + rz/650))
        color = (int(min(255, color[0]*k)), int(min(255, color[1]*k)), int(min(255, color[2]*k)))
        pen.rectangle((px-size, py-size, px+size, py+size), fill=color)
        if size == 2.4 and rz > 0:
            gpen.ellipse((px-5, py-5, px+5, py+5), fill=tuple(v//2 for v in color))

    if grow >= .98:                              # dotted golden star
        sy = FLOOR - height(1) - 22
        star(gpen, CX, sy, 42, (190, 145, 40))
        mask = Image.new("L", (W, H))
        star(ImageDraw.Draw(mask), CX, sy, 30, 255)
        for y in range(int(sy)-32, int(sy)+32, 3):
            for x in range(CX-32, CX+32, 3):
                if mask.getpixel((x, y)):
                    pen.rectangle((x-1, y-1, x+1, y+1), fill=(255, random.randint(215, 250), 130))
    img = ImageChops.screen(img, glow.filter(ImageFilter.GaussianBlur(6)))
    img.paste(title_layer, ((W - title_layer.width)//2, 0), title_layer)
    return img

# ---------------- the penguin ----------------
def dotted(img, gap=4):
    """Turn a smooth picture into a picture made of dots."""
    out = Image.new("RGBA", img.size)
    pen = ImageDraw.Draw(out)
    for y in range(1, img.height, gap):
        for x in range(1, img.width, gap):
            r, g, b, a = img.getpixel((x, y))
            if a > 120:
                k = 1 + random.uniform(-.1, .1)
                color = (min(255, int(r*k)), min(255, int(g*k)), min(255, int(b*k)), 255)
                pen.ellipse((x-gap*.6, y-gap*.6, x+gap*.6, y+gap*.6), fill=color)
    return out

def envelope(width, opened=False):
    w, h = width, int(width * .66)
    img = Image.new("RGBA", (w, h + h//2))
    pen, top = ImageDraw.Draw(img), h//2
    if opened:
        pen.polygon([(0, top), (w//2, 0), (w, top)], fill=(215, 190, 140))
    pen.rectangle((0, top, w-1, top+h-1), fill=(248, 232, 190))
    line = max(2, w//45)
    pen.line((0, top+h, w//2, top+h*.45, w, top+h), fill=(185, 150, 100), width=line)
    if not opened:
        pen.polygon([(0, top), (w, top), (w//2, top+h*.62)], fill=(232, 208, 158))
        pen.line((0, top, w//2, top+h*.62, w, top), fill=(160, 120, 75), width=line)
        r = w * .1
        pen.ellipse((w/2-r, top+h*.55-r, w/2+r, top+h*.55+r), fill=(190, 30, 45))
    return img

NAVY, WHITE, ORANGE, RED = (60, 85, 140), (245, 248, 255), (250, 165, 45), (215, 35, 50)

def hat(pen):
    pen.polygon([(65, 62), (105, 8), (135, 20), (172, 55), (150, 68)], fill=RED)
    pen.ellipse((158, 45, 188, 75), fill=WHITE)
    pen.rounded_rectangle((58, 55, 168, 78), 11, fill=WHITE)

def penguin_side(step):
    """Walking to the right, holding the envelope. step: 0 to 7."""
    img = Image.new("RGBA", (220, 250))
    pen = ImageDraw.Draw(img)
    swing = math.sin(step * math.pi / 4)
    for side in (-1, 1):                                  # feet
        x = 100 + side*swing*30
        lift = max(0, side*math.cos(step*math.pi/4)) * 12
        pen.ellipse((x-18, 222-lift, x+32, 242-lift), fill=ORANGE)
    pen.ellipse((48, 55, 168, 232), fill=NAVY)
    pen.ellipse((95, 105, 166, 222), fill=WHITE)
    pen.ellipse((105, 72, 165, 132), fill=WHITE)
    pen.ellipse((135, 88, 151, 108), fill=(15, 15, 30))
    pen.polygon([(158, 105), (196, 116), (158, 128)], fill=ORANGE)
    pen.rounded_rectangle((62, 132, 162, 152), 9, fill=RED)
    hat(pen)
    img.alpha_composite(envelope(76), (128, 130))
    pen.line((95, 160, 140, 195), fill=(40, 58, 105), width=26)        # flipper
    return dotted(img.rotate(swing*5, center=(105, 225), resample=Image.BICUBIC))

def penguin_front(offer, holding=True):
    """Facing us. offer: 0 to 1, how far the envelope is held out."""
    img = Image.new("RGBA", (220, 250))
    pen = ImageDraw.Draw(img)
    for x in (55, 115):
        pen.ellipse((x, 222, x+50, 244), fill=ORANGE)
    pen.ellipse((45, 55, 175, 235), fill=NAVY)
    pen.ellipse((64, 125, 156, 228), fill=WHITE)
    for x in (62, 102):
        pen.ellipse((x, 72, x+56, 134), fill=WHITE)
    for x in (82, 122):
        pen.ellipse((x, 90, x+16, 112), fill=(15, 15, 30))
    for x in (66, 134):
        pen.ellipse((x, 114, x+20, 125), fill=(255, 150, 170))
    pen.polygon([(96, 115), (124, 115), (110, 133)], fill=ORANGE)
    pen.rounded_rectangle((55, 137, 165, 156), 9, fill=RED)
    hat(pen)
    if holding:
        w = int(94 + 14*offer)
        img.alpha_composite(envelope(w), (110 - w//2, int(137 + 6*offer)))
    for x0, x1 in ((56, 68), (164, 152)):                               # flippers
        pen.line((x0, 150, x1, 196 + 5*offer), fill=(40, 58, 105), width=24)
    return dotted(img)

def letter_page(count):
    """The letter with the first `count` characters typed."""
    page = Image.new("RGBA", (W, H), (0, 0, 0, 190))
    pen = ImageDraw.Draw(page)
    pen.rectangle((235, 40, 785, 700), fill=(0, 0, 0, 130))
    pen.rectangle((225, 30, 775, 690), fill=(241, 225, 184, 255))
    for i in range(14):
        pen.rectangle((225+i, 30+i, 775-i, 690-i), outline=(165+i*5, 132+i*7, 88+i*7, 255))
    for x, y, text, f in LAYOUT:
        if count <= 0:
            break
        pen.text((x + 100, y - 35), text[:count], font=f, fill=(75, 42, 22, 255))
        count -= len(text)
    return page

def main():
    global LAYOUT
    root = tk.Tk()
    root.title("Merry Christmas")
    root.configure(bg="black")
    k = min(1.0, (root.winfo_screenheight() - 120) / H, root.winfo_screenwidth() / W)
    w, h = int(W*k), int(H*k)
    canvas = tk.Canvas(root, width=w, height=h, bg="#030712", highlightthickness=0)
    canvas.pack(expand=True)
    root.geometry(f"{w}x{h}+{(root.winfo_screenwidth() - w)//2}+10")

    def photo(img):
        return ImageTk.PhotoImage(img.resize((max(1, int(img.width*k)), max(1, int(img.height*k))),
                                             Image.LANCZOS))

    loading = canvas.create_text(w//2, h//2, fill="white", font=("Segoe UI", 16))
    frames, total = [], GROW + GIFTS + SPIN
    for i in range(total):
        angle = 2*math.pi*i/SPIN
        frames.append(photo(render_scene(angle, min(1, i/(GROW-5)),
                                         max(0, min(1, (i-GROW)/(GIFTS-4))), i)))
        canvas.itemconfig(loading, text=f"Preparing your surprise... {(i+1)*100//total}%")
        root.update()
    walk = [photo(penguin_side(i)) for i in range(8)]
    offer = [photo(penguin_front((1 - math.cos(i*math.pi/10))/2)) for i in range(20)]
    empty = photo(penguin_front(0, holding=False))
    canvas.delete(loading)
    LAYOUT = letter_layout()
    chars = sum(len(line[2]) for line in LAYOUT)

    background = canvas.create_image(0, 0, anchor="nw")
    flakes = []
    for _ in range(120):
        x, y, size = random.uniform(0, w), random.uniform(-h, h), random.choice([2, 2, 3, 4])
        flakes.append((canvas.create_oval(x, y, x+size, y+size, fill="#dfe8ff", outline=""), size))
    penguin = canvas.create_image(-200, 735*k, anchor="s")
    overlay = canvas.create_image(0, 0, anchor="nw")
    hint = canvas.create_text(w//2, 118*k, fill="white", font=("Segoe UI", 12, "bold"))
    canvas.coords(hint, w - 150*k, h - 20)
    state = {"mode": "intro", "step": 0, "frame": 0}
    WALK = 100                                        # ticks the penguin walks

    def set_mode(mode):
        state["mode"], state["step"] = mode, 0

    def show(img):
        canvas.overlay_photo = photo(img)
        canvas.itemconfig(overlay, image=canvas.overlay_photo)

    def envelope_picture(t, lid_open=False):          # t: 0 in the penguin's hands, 1 big
        t = t*t*(3 - 2*t)
        width = int(104 + 340*t)
        env = dotted(envelope(width, lid_open), 4)
        page = Image.new("RGBA", (W, H), (0, 0, 0, int(190*t)))
        cy = 673 + (390 - 673)*t
        page.alpha_composite(env, (CX - env.width//2, int(cy - env.height*.62)))
        return page

    def back():
        canvas.itemconfig(button_window, state="hidden")
        set_mode("closing")

    button = tk.Button(root, text="\u2190 Return", command=back, font=("Segoe UI", 12, "bold"),
                       bg="#b3202c", fg="white", activebackground="#8d1620",
                       activeforeground="white", relief="flat", padx=18, pady=3, cursor="hand2")
    button_window = canvas.create_window(w//2, h - 22, window=button, state="hidden")

    def click(event):
        x, y = event.x/k, event.y/k
        if state["mode"] == "offer" and abs(x - CX) < 75 and 625 < y < 725:
            canvas.itemconfig(penguin, image=empty)
            set_mode("zoom")
        elif state["mode"] == "typing":
            state["step"] = chars                     # click to show everything

    def tick():
        mode, step, f = state["mode"], state["step"], state["frame"]
        start = GROW + GIFTS
        canvas.itemconfig(background, image=frames[f if f < start else start + (f-start) % SPIN])
        state["frame"] += 1
        words = ""
        if mode == "intro":
            if f >= start:
                set_mode("walk")
        elif mode == "walk":
            t = min(1, step/WALK)
            canvas.coords(penguin, (-100 + (CX+100)*t)*k, (735 - abs(math.sin(step*math.pi/8))*5)*k)
            canvas.itemconfig(penguin, image=walk[step//2 % 8])
            if t >= 1:
                set_mode("offer")
        elif mode == "offer":
            canvas.coords(penguin, CX*k, 735*k)
            canvas.itemconfig(penguin, image=offer[step % 20])
            words = "Click the envelope \u2665"
        elif mode == "zoom":
            show(envelope_picture(min(1, step/14)))
            if step >= 22:
                set_mode("rise")
        elif mode == "rise":                          # flap opens, letter comes up
            t = min(1, step/20)
            page = envelope_picture(1, True)
            sheet = letter_page(0).crop((225, 30, 776, 691))
            size = .35 + .65*t
            sheet = sheet.resize((int(551*size), int(661*size)))
            page.alpha_composite(sheet, (CX - sheet.width//2,
                                         int((H - sheet.height)//2 - 10 + 90*math.sin(math.pi*t)*-1 + 60*(1-t))))
            show(page)
            if t >= 1:
                canvas.itemconfig(button_window, state="normal")
                set_mode("typing")
        elif mode == "typing":
            show(letter_page(min(chars, step*2)))
            if step*2 >= chars:
                set_mode("letter")
        elif mode == "closing":
            show(envelope_picture(1 - min(1, step/12)))
            if step >= 12:
                canvas.itemconfig(overlay, image="")
                set_mode("offer")
        canvas.itemconfig(hint, text=words)
        if state["mode"] == mode:
            state["step"] += 1
        for item, size in flakes:
            canvas.move(item, random.uniform(-1, 1), size*.8)
            x, y = canvas.coords(item)[:2]
            if y > h:
                canvas.move(item, random.uniform(0, w) - x, -h - 5)
        root.after(60, tick)

    canvas.bind("<Button-1>", click)
    tick()
    root.mainloop()

if __name__ == "__main__":
    main()