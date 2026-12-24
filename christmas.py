"""Spinning Christmas tree with a secret letter. Run: py christmas.py"""
import functools, math, random, tkinter as tk
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageTk

W, H = 800, 780
GROW, SPIN = 55, 90                  # number of animation frames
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

# ---------------- the tree (3D points) ----------------
BOTTOM, TOP = 130, 620                       # height above the window bottom
needles, lights, balls = [], [], []

def radius(h):                               # h: 0 bottom to 1 top; makes layered branches
    tier = (h * 7) % 1
    return 215 * (1 - h) * (1.12 - 0.42 * tier) + 8

for _ in range(11000):
    h = random.random() ** 1.25
    a = random.uniform(0, 2 * math.pi)
    d = random.uniform(0.35, 1) ** 0.5
    r = radius(h) * d
    y = BOTTOM + h * (TOP - BOTTOM) - 22 * d * d
    g = int(45 + 110 * d * random.uniform(0.6, 1))
    color = (int(g * 0.2), g, int(g * 0.42))
    if d > 0.9 and random.random() < 0.12:
        color = (205, 235, 225)              # frosty tips
    needles.append((r * math.cos(a), y, r * math.sin(a), color, a))

for i in range(420):                         # golden spiral garland
    h = i / 430
    a = h * 2 * math.pi * 5.5
    r = radius(h) * 1.02
    lights.append((r * math.cos(a), BOTTOM + h * (TOP - BOTTOM) - 14, r * math.sin(a),
                   (255, 200, 80), 2, i % 10))
for i in range(150):                         # twinkling lights
    h, a = random.random() ** 1.2, random.uniform(0, 2 * math.pi)
    r = radius(h)
    lights.append((r * math.cos(a), BOTTOM + h * (TOP - BOTTOM) - 18, r * math.sin(a),
                   random.choice([(255, 80, 80), (255, 225, 130), (90, 180, 255),
                                  (255, 255, 255)]), 3, random.randrange(10)))
for i in range(38):                          # ornaments
    h, a = (i + 0.5) / 42, i * 2.4
    r = radius(h) * 0.97
    balls.append((r * math.cos(a), BOTTOM + h * (TOP - BOTTOM) - 24, r * math.sin(a),
                  [(200, 25, 40), (225, 170, 40), (40, 100, 200), (190, 195, 210)][i % 4],
                  12 - int(h * 5)))

title_layer = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
_pen = ImageDraw.Draw(title_layer)
_pen.text((W / 2, 58), TITLE, font=font(58, ("segoescb.ttf", "Gabriola.ttf")), anchor="mm",
          fill=(220, 30, 45, 255), stroke_width=4, stroke_fill=(220, 30, 45, 255))
title_layer = title_layer.filter(ImageFilter.GaussianBlur(9))
ImageDraw.Draw(title_layer).text(
    (W / 2, 58), TITLE, font=font(58, ("segoescb.ttf", "Gabriola.ttf")), anchor="mm",
    fill=(255, 236, 180, 255), stroke_width=2, stroke_fill=(170, 20, 35, 255))

def star(pen, x, y, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        k = r if i % 2 == 0 else r * 0.45
        pts.append((x + k * math.cos(a), y + k * math.sin(a)))
    pen.polygon(pts, fill=fill)

def render_tree(angle, grow=1.0, tick=0, fade=1.0):
    img = Image.new("RGB", (W, H), (7, 12, 30))
    glow = Image.new("RGB", (W, H), "black")
    pen, gpen = ImageDraw.Draw(img), ImageDraw.Draw(glow)
    pen.ellipse((-150, 660, 950, 900), fill=(190, 205, 230))           # snowy floor
    pen.ellipse((180, 672, 620, 735), fill=(150, 170, 205))            # tree shadow
    pen.rectangle((378, H - 160, 422, H - 80), fill=(90, 55, 30))      # trunk
    limit = BOTTOM - 40 + (TOP - BOTTOM + 60) * grow
    c, s = math.cos(angle), math.sin(angle)

    items = []
    for group, data in enumerate((needles, lights, balls)):
        for p in data:
            if p[1] > limit:
                continue
            x, y, z = p[0], p[1], p[2]
            rx, rz = x * c + z * s, -x * s + z * c
            items.append((rz, W / 2 + rx, H - y + rz * 0.16, group, p))

    for rz, px, py, group, p in sorted(items, key=lambda i: i[0]):
        shade = max(0.4, min(1.15, 0.8 + rz / 500))
        color = tuple(min(255, int(v * shade)) for v in p[3])
        if group == 0:                                   # needle stroke
            side = math.cos(p[4] - angle)
            pen.line((px - side * 5, py - 3, px + side * 5, py + 4), fill=color, width=2)
        elif group == 1:                                 # light
            if rz < -30:
                continue
            size = p[4]
            if size == 3 and (tick + p[5]) % 10 < 3:
                color = tuple(v // 2 for v in color)
            else:
                gpen.ellipse((px - size*3, py - size*3, px + size*3, py + size*3), fill=color)
            pen.ellipse((px - size, py - size, px + size, py + size), fill=color)
        else:                                            # ornament ball
            size = p[4]
            pen.ellipse((px - size, py - size, px + size, py + size), fill=color)
            pen.ellipse((px - size*.6, py - size*.6, px, py),
                        fill=tuple(min(255, v + 110) for v in color))

    if grow >= 0.98:                                     # star on top
        star(gpen, W / 2, H - TOP - 8, 46, (255, 200, 60))
        star(pen, W / 2, H - TOP - 8, 30, (255, 225, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    img = ImageChops.screen(img, glow)
    faded = title_layer.copy()
    faded.putalpha(title_layer.getchannel("A").point(lambda v: int(v * fade)))
    img.paste(faded, (0, 0), faded)
    return img

# ---------------- gifts ----------------
def tint(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])

def shaded(mask, color, shine=0.35):
    """Fill a shape with satin-like light: dark on the right, a bright streak on the left."""
    box = mask.getbbox()
    strip = Image.new("RGB", (64, 1))
    for i in range(64):
        u = i / 63
        light = 1.12 - 0.55 * u + shine * math.exp(-((u - 0.25) / 0.09) ** 2)
        strip.putpixel((i, 0), tint(color, light))
    layer = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    layer.paste(strip.resize((box[2]-box[0], box[3]-box[1])), box[:2])
    layer.putalpha(mask)
    return layer

def piece(img, points, color, shine=0.35):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    img.alpha_composite(shaded(mask, color, shine))

def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def wrapping(img, x0, y0, x1, y1, paper):
    """Tiny gold snowflakes printed on the wrapping paper."""
    pen = ImageDraw.Draw(img)
    for row, y in enumerate(range(y0 + 40, y1 - 20, 66)):
        for x in range(x0 + 40 + (row % 2) * 36, x1 - 20, 72):
            for i in range(3):
                dx, dy = 15*math.cos(i*math.pi/3), 15*math.sin(i*math.pi/3)
                pen.line((x-dx, y-dy, x+dx, y+dy), fill=tint((235, 205, 130), 0.9) + (255,), width=3)

@functools.lru_cache(maxsize=None)          # draw each box picture only once
def gift(paper, ribbon, lid_up=0.0):
    """A 300x380 picture of a gift box, drawn at 3x size so the edges are smooth."""
    img = Image.new("RGBA", (900, 1140), (0, 0, 0, 0))
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((60, 1060, 860, 1135), fill=(0, 0, 0, 130))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(16)))
    pen = ImageDraw.Draw(img)
    if lid_up > 0:                                              # inside of the box
        pen.polygon([(105, 600), (170, 545), (800, 545), (735, 600)], fill=tint(paper, .3))
        light = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(light).ellipse((150, 480, 750, 640), fill=(255, 220, 120, int(230*lid_up)))
        img.alpha_composite(light.filter(ImageFilter.GaussianBlur(30)))
    piece(img, rect(105, 600, 735, 1100), paper, .2)            # front
    piece(img, [(735, 600), (800, 545), (800, 1045), (735, 1100)], tint(paper, .6), 0)
    wrapping(img, 105, 600, 735, 1100, paper)
    piece(img, rect(365, 600, 475, 1100), ribbon, .55)
    for x in (375, 465):                                        # stitched ribbon edges
        pen.line((x, 605, x, 1095), fill=tint(ribbon, 1.3), width=4)

    lid = Image.new("RGBA", (900, 500), (0, 0, 0, 0))
    piece(lid, [(80, 330), (150, 270), (830, 270), (760, 330)], tint(paper, 1.2), .2)   # top
    piece(lid, [(760, 330), (830, 270), (830, 370), (760, 440)], tint(paper, .65), 0)
    piece(lid, rect(80, 330, 760, 440), tint(paper, 1.05), .25)
    piece(lid, rect(365, 330, 475, 440), ribbon, .55)
    piece(lid, [(365, 330), (435, 270), (545, 270), (475, 330)], tint(ribbon, 1.1))
    for side in (-1, 1):                                        # bow
        def at(x, y):
            return (455 + side * x, y)
        piece(lid, [at(20, 310), at(100, 385), at(140, 455), at(95, 440), at(65, 470), at(5, 325)], tint(ribbon, .85))
        piece(lid, [at(0, 295), at(70, 180), at(170, 135), at(235, 175), at(225, 260), at(130, 310), at(20, 325)], ribbon, .5)
        piece(lid, [at(35, 285), at(95, 215), at(165, 180), at(190, 205), at(170, 250), at(100, 285)], tint(ribbon, .55), 0)
    piece(lid, [(415, 270), (495, 270), (510, 335), (400, 335)], tint(ribbon, 1.1), .6)
    lid = lid.rotate(24 * lid_up, resample=Image.BICUBIC, center=(455, 380))
    img.alpha_composite(lid, (int(20 * lid_up), int(270 - 250 * lid_up)))
    return img.resize((300, 380), Image.LANCZOS)

# ---------------- the scroll and the letter ----------------
def scroll(half):
    """A parchment scroll: two rods with `half` pixels of paper above and below center."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pen = ImageDraw.Draw(img)
    mid = H // 2 - 15
    top, bottom = mid - half, mid + half
    if half > 0:
        pen.rectangle((135, top, 665, bottom), fill=(240, 222, 180, 255))
        for i in range(30):
            c = (170 + i*2, 135 + i*3, 85 + i*3, 255)
            pen.line((135 + i, top, 135 + i, bottom), fill=c)
            pen.line((665 - i, top, 665 - i, bottom), fill=c)
    for y in (top, bottom):                                    # rolled ends
        for i in range(-24, 25):
            light = 1.15 - ((i + 8) / 36) ** 2
            pen.line((120, y + i, 680, y + i), fill=tint((225, 198, 145), light) + (255,))
        for x in (103, 697):
            pen.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(120, 70, 30, 255))
            pen.ellipse((x - 10, y - 14, x + 4, y), fill=(200, 140, 70, 255))
    if half < 30:                                              # tied with a red ribbon
        piece(img, rect(370, mid - half - 28, 430, mid + half + 28), (190, 30, 45), .5)
        pen.ellipse((378, mid - 22, 422, mid + 22), fill=(150, 20, 30, 255))
        star(pen, 400, mid, 13, (240, 200, 90, 255))
    return img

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

# ---------------- the waving penguin ----------------
def penguin(wave):
    """wave: -1 to 1, how far the flipper swings."""
    img = Image.new("RGBA", (540, 660), (0, 0, 0, 0))
    pen = ImageDraw.Draw(img)
    navy, white = (45, 62, 100), (250, 250, 255)
    pen.ellipse((100, 605, 440, 655), fill=(0, 0, 0, 70))
    for x in (150, 290):
        pen.ellipse((x, 575, x + 110, 630), fill=(245, 160, 40))
    pen.ellipse((60, 320, 150, 500), fill=navy)                        # resting flipper
    pen.ellipse((100, 160, 440, 610), fill=navy)
    pen.ellipse((145, 320, 395, 595), fill=white)
    for x in (145, 260):
        pen.ellipse((x, 220, x + 135, 370), fill=white)
    for x in (205, 300):
        pen.ellipse((x, 260, x + 38, 310), fill=(20, 20, 30))
        pen.ellipse((x + 8, 268, x + 22, 284), fill=white)
    for x in (158, 340):
        pen.ellipse((x, 322, x + 50, 350), fill=(255, 160, 175))
    pen.polygon([(235, 325), (305, 325), (270, 368)], fill=(245, 160, 40))
    pen.rounded_rectangle((125, 385, 415, 440), 26, fill=(205, 30, 45))      # scarf
    pen.rounded_rectangle((300, 420, 355, 520), 18, fill=(175, 20, 35))
    pen.polygon([(150, 195), (250, 45), (330, 70), (430, 160), (370, 195)], fill=(205, 30, 45))
    pen.ellipse((395, 135, 465, 205), fill=white)
    pen.rounded_rectangle((135, 165, 400, 220), 27, fill=white)
    arm = Image.new("RGBA", img.size, (0, 0, 0, 0))                    # waving flipper
    ImageDraw.Draw(arm).ellipse((385, 250, 465, 440), fill=navy)
    arm = arm.rotate(-10 + 25 * wave, resample=Image.BICUBIC, center=(415, 425))
    img.alpha_composite(arm)
    return img.resize((150, 183), Image.LANCZOS)

# ---------------- the window ----------------
def main():
    root = tk.Tk()
    root.title("Merry Christmas")
    root.configure(bg="black")
    k = min(1.0, (root.winfo_screenheight() - 120) / H)        # fit your screen
    w, h = int(W * k), int(H * k)
    canvas = tk.Canvas(root, width=w, height=h, bg="#070c1e", highlightthickness=0)
    canvas.pack(expand=True)
    root.geometry(f"{w}x{h}+{(root.winfo_screenwidth() - w)//2}+10")

    def photo(img):
        return ImageTk.PhotoImage(img.resize((int(img.width*k), int(img.height*k)), Image.LANCZOS))

    loading = canvas.create_text(w//2, h//2, fill="white", font=("Segoe UI", 16))
    frames = []
    for i in range(GROW + SPIN):
        angle = 2 * math.pi * i / SPIN
        grow = min(1, i / (GROW - 5))
        frames.append(photo(render_tree(angle, grow, i, min(1, i / 20))))
        canvas.itemconfig(loading, text=f"Decorating the tree... {(i+1)*100//(GROW+SPIN)}%")
        root.update()
    canvas.delete(loading)

    background = canvas.create_image(0, 0, anchor="nw")
    # three gifts on the floor: (paper, ribbon, center x, bottom y, scale)
    specs = [((35, 125, 75), (235, 200, 90), 235, 752, .38),
             ((190, 30, 45), (245, 205, 90), 400, 756, .46),
             ((40, 80, 165), (230, 235, 245), 565, 752, .38)]
    small, gift_items = [], []
    for paper, ribbon, cx, by, sc in specs:
        small.append(photo(gift(paper, ribbon).resize((int(300*sc), int(380*sc)))))
        gift_items.append(canvas.create_image(cx*k, by*k, anchor="s", image=small[-1],
                                              state="hidden"))
    flakes = []
    for _ in range(130):
        x, y, size = random.uniform(0, w), random.uniform(-h, h), random.choice([2, 2, 3, 4])
        flakes.append((canvas.create_oval(x, y, x+size, y+size, fill="white", outline=""), size))
    overlay = canvas.create_image(0, 0, anchor="nw")
    hint = canvas.create_text(w//2, h - 12, fill="#14233f", font=("Segoe UI", 11, "bold"))

    layout = letter_layout()
    total_chars = sum(len(line[2]) for line in layout)
    waves = [photo(penguin(math.sin(i * math.pi / 5))) for i in range(10)]
    buddy = canvas.create_image(82*k, 748*k, anchor="s", state="hidden")
    canvas.tag_lower(buddy, overlay)          # the letter stays in front of the penguin
    paper, ribbon = specs[1][:2]
    for i in range(11):                      # prepare the opening box ahead of time
        gift(paper, ribbon, i / 10)
    state = {"mode": "tree", "step": 0, "frame": 0}

    def show(img):                        # draw a picture on top of everything
        overlay_photo = photo(img)
        canvas.itemconfig(overlay, image=overlay_photo)
        canvas.overlay_photo = overlay_photo

    def box_picture(t, lid=0.0):          # t: 0 on the floor, 1 big in the middle
        t = t * t * (3 - 2 * t)
        sc = .46 + (1.25 - .46) * t
        box = gift(paper, ribbon, round(lid, 1)).resize((int(300*sc), int(380*sc)), Image.LANCZOS)
        cx, by = 400, 756 + (660 - 756) * t
        page = Image.new("RGBA", (W, H), (0, 0, 0, int(175 * t)))
        page.alpha_composite(box, (int(cx - box.width/2), int(by - box.height)))
        return page

    def set_mode(mode):
        state["mode"], state["step"] = mode, 0

    def dim(picture):
        page = Image.new("RGBA", (W, H), (0, 0, 0, 185))
        page.alpha_composite(picture)
        return page

    def small_scroll(box, size, rise):        # scroll coming out of the open box
        mini = scroll(0).crop((80, 320, 720, 430)).resize((int(640*size), int(110*size)), Image.LANCZOS)
        box.alpha_composite(mini, ((W - mini.width)//2, int(rise - mini.height/2)))
        return box

    def typed(count):
        page = scroll(310)
        pen = ImageDraw.Draw(page)
        for x, y, text, f in layout:
            if count <= 0:
                break
            part = text[:count]
            pen.text((x, y), part, font=f, fill=(75, 42, 22, 255))
            if count < len(text):                              # typing cursor
                cx = x + pen.textlength(part, font=f) + 3
                pen.line((cx, y + 6, cx, y + f.size + 4), fill=(75, 42, 22, 255), width=2)
            count -= len(text)
        return dim(page)

    def back():
        button_window_state("hidden")
        set_mode("closing")

    button = tk.Button(root, text="\u2190 Back", command=back, font=("Segoe UI", 12, "bold"),
                       bg="#b3202c", fg="white", activebackground="#8d1620",
                       activeforeground="white", relief="flat", padx=18, pady=3, cursor="hand2")
    button_window = canvas.create_window(w//2, h - 25, window=button, state="hidden")

    def button_window_state(value):
        canvas.itemconfig(button_window, state=value)

    def click(event):
        mode = state["mode"]
        x, y = event.x / k, event.y / k
        if mode == "tree" and state["frame"] >= GROW and 330 <= x <= 470 and 615 <= y <= 770:
            canvas.itemconfig(gift_items[1], state="hidden")
            set_mode("zooming")
        elif mode == "zoomed":
            set_mode("opening")
        elif mode == "scroll":
            button_window_state("hidden")
            set_mode("unrolling")
        elif mode == "typing":                  # click again to show the whole letter
            state["step"] = total_chars

    def tick():
        mode, step = state["mode"], state["step"]
        f = state["frame"]
        if mode == "tree":
            canvas.itemconfig(background, image=frames[f if f < GROW else GROW + (f-GROW) % SPIN])
            state["frame"] += 1
            if f == GROW:
                for item in gift_items:
                    canvas.itemconfig(item, state="normal")
            canvas.itemconfig(hint, fill="#14233f", text="Click the middle gift \u2665" if f >= GROW else "")
        else:
            words = {"zoomed": "Click the gift to open it", "scroll": "Click the scroll \u2665"}
            canvas.coords(hint, w//2, h*.21 if mode == "scroll" else h - 12)
            canvas.itemconfig(hint, fill="white", text=words.get(mode, ""))
        if f > GROW + 3:                        # the penguin hops in, then keeps waving
            hop = max(0, 1 - (f - GROW - 3) / 10)
            canvas.coords(buddy, 82*k, (748 + 210*hop)*k)
            canvas.itemconfig(buddy, state="normal", image=waves[state.get("tick", 0) % 10])
        state["tick"] = state.get("tick", 0) + 1
        if mode == "zooming":
            show(box_picture(min(1, step / 12)))
            if step >= 12:
                set_mode("zoomed")
        elif mode == "opening":
            t = min(1, step / 24)
            page = box_picture(1, min(1, t * 1.8))
            if t > .45:                                  # the scroll floats up out of the box
                g = (t - .45) / .55
                small_scroll(page, .25 + .55*g, 520 - 300*g)
            show(page)
            if t >= 1:
                button_window_state("normal")
                set_mode("scroll")
        elif mode == "unrolling":
            if step <= 10:                               # zoom toward you
                g = step / 10
                page = box_picture(1, 1)
                page.paste((0, 0, 0, int(175 + 10*g)), (0, 0, W, H))
                show(small_scroll(page, .8 + .2*g, 220 + 145*g))
            else:                                        # unroll
                g = min(1, (step - 10) / 18)
                show(dim(scroll(int(310 * g * g * (3 - 2*g)))))
                if g >= 1:
                    button_window_state("normal")
                    set_mode("typing")
        elif mode == "typing":
            show(typed(step * 2))
            if step * 2 >= total_chars:
                show(typed(total_chars))
                set_mode("letter")
        elif mode == "closing":
            show(box_picture(1 - min(1, step / 10)))
            if step >= 10:
                canvas.itemconfig(overlay, image="")
                canvas.itemconfig(gift_items[1], state="normal")
                set_mode("tree")
        if state["mode"] == mode:
            state["step"] += 1
        for item, size in flakes:                        # falling snow
            canvas.move(item, random.uniform(-1, 1), size * 0.9)
            x, y = canvas.coords(item)[:2]
            if y > h:
                canvas.move(item, random.uniform(0, w) - x, -h - 5)
        root.after(60, tick)

    canvas.bind("<Button-1>", click)
    tick()
    root.mainloop()

if __name__ == "__main__":
    main()