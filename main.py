#!/usr/bin/env python3
"""Aica News 5 Dec - a one-page newspaper front page summing up the
world news of Saturday 5 December 2026, drawn entirely in code.

Draws a 1024x1024 PNG with PIL only. Uses ONLY PIL's built-in default
bitmap font (ImageFont.load_default) - no .ttf/.otf files, no system
fonts - so the program runs identically in any sandbox. Output is
fully deterministic: no network, no clock, no randomness.

Stories (all first reported on 5 December 2026, or on the morning
news cycle of that day):
  1. US F-16 goes down over the Strait of Hormuz; a drone boat
     rescues the pilot (AP / Wall Street Journal).
  2. Nvidia misses its SEC 10-Q deadline and admits "material
     weaknesses" in its financial controls; shares fall 7.8%.
  3. Trump posthumously pardons jazz legend Billie Holiday.
  4. Trump offers UFC chief Dana White the White House press
     secretary job.
  5. Fort Hood gunman Nidal Hasan faces a firing squad on Saturday
     after the Supreme Court refuses to halt the execution.
  6. Eisenkot races to form an Israeli government before the
     Sunday deadline.
  Also: Germany summons Russia's envoy; UN seeks $2.8bn for the
  Horn of Africa.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 243, 230)
INK = (17, 17, 17)
RED = (163, 18, 18)
NAVY = (22, 54, 92)
SKY = (188, 214, 232)
SEA = (31, 78, 121)
GREY = (90, 90, 90)

FONT = ImageFont.load_default()


def render_text(text, scale, fill):
    """Render text with the default bitmap font, scaled up with NEAREST
    so the blocky letters stay crisp. Returns an RGBA image."""
    bbox = FONT.getbbox(text)
    tw = max(bbox[2] - bbox[0], 1)
    th = max(bbox[3] - bbox[1], 1)
    tmp = Image.new("RGBA", (tw + 2, th + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.text((1 - bbox[0], 1 - bbox[1]), text, font=FONT, fill=fill + (255,))
    return tmp.resize((tmp.width * scale, tmp.height * scale), Image.NEAREST)


def put(img, x, y, text, scale, fill=INK, anchor="l"):
    """Paste scaled text. anchor 'l' = left edge at x, 'c' = centred on x."""
    t = render_text(text, scale, fill)
    if anchor == "c":
        x = x - t.width // 2
    img.paste(t, (x, y), t)
    return t.width


def text_width(text, scale):
    return int(FONT.getlength(text)) * scale


def wrap(text, max_width, scale):
    """Greedy word wrap; max_width is in final pixels."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(img, x, y, text, max_width, scale, fill=INK, leading=None):
    """Draw a wrapped paragraph; returns the y below the last line."""
    lh = leading if leading is not None else 11 * scale + 4
    for line in wrap(text, max_width, scale):
        put(img, x, y, line, scale, fill)
        y += lh
    return y


def rule(img, x0, y, x1, width=2, fill=INK):
    d = ImageDraw.Draw(img)
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_jet_scene(img, x, y, w, h):
    """A simple flat illustration: an F-16 over the sea at dusk."""
    d = ImageDraw.Draw(img)
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    # sun
    cx, cy, r = x + w - 90, y + 52, 30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 190, 90))
    # clouds
    for cx0 in (x + 40, x + 300, x + 620):
        d.ellipse([cx0, y + 26, cx0 + 90, y + 44], fill=(235, 240, 244))
        d.ellipse([cx0 + 30, y + 16, cx0 + 110, y + 38], fill=(235, 240, 244))
    # sea
    sea_y = y + int(h * 0.62)
    d.rectangle([x, sea_y, x + w, y + h], fill=SEA)
    for wy in (sea_y + 14, sea_y + 34, sea_y + 54):
        for wx in range(x + 20, x + w - 40, 90):
            d.line([(wx, wy), (wx + 48, wy)], fill=(200, 225, 240), width=3)
    # drone boat on the sea, right side so the caption stays clear
    bx, by = x + w - 220, sea_y + 22
    d.rectangle([bx, by, bx + 74, by + 12], fill=(40, 40, 40))
    d.rectangle([bx + 22, by - 10, bx + 46, by], fill=(40, 40, 40))
    d.line([(bx + 34, by - 10), (bx + 34, by - 26)], fill=(40, 40, 40), width=3)
    # F-16 silhouette, nose to the right: slim dart fuselage, small tail
    # fin up, one swept wing down
    jx, jy = x + 330, y + 26
    d.polygon([(jx, jy + 24), (jx + 90, jy + 20), (jx + 250, jy + 22),
               (jx + 320, jy + 26), (jx + 330, jy + 28), (jx + 320, jy + 30),
               (jx + 250, jy + 34), (jx + 90, jy + 36), (jx, jy + 32)],
              fill=(35, 35, 35))
    d.polygon([(jx + 110, jy + 20), (jx + 124, jy + 2),
               (jx + 144, jy + 20)], fill=(35, 35, 35))
    d.polygon([(jx + 150, jy + 36), (jx + 188, jy + 54),
               (jx + 204, jy + 36)], fill=(35, 35, 35))
    d.ellipse([jx + 238, jy + 20, jx + 262, jy + 26], fill=(35, 35, 35))
    # caption
    put(img, x + 12, y + h - 26,
        "AN F-16 OVER THE GULF - THE PILOT WAS PICKED UP BY A DRONE BOAT",
        1, fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36                      # margin
    right = W - mx

    # ---- top rules and masthead ----
    rule(img, mx, 22, right, 4)
    put(img, W // 2, 34, "THE WORLD TODAY", 9, INK, anchor="c")
    rule(img, mx, 138, right, 2)

    # ---- date band: the day this page sums up ----
    d.rectangle([mx, 150, right, 196], fill=RED)
    put(img, W // 2, 158, "SATURDAY 5 DECEMBER 2026", 3,
        fill=(255, 255, 255), anchor="c")
    put(img, mx, 206, "THE NEWS OF ONE DAY, IN ONE PAGE", 1, GREY)
    tw = text_width("No. 339", 1)
    put(img, right - tw, 206, "No. 339", 1, GREY)

    # ---- lead story ----
    y = 232
    put(img, mx, y, "LEAD STORY  -  THE GULF", 2, RED)
    y += 30
    y = para(img, mx, y, "F-16 DOWN OVER THE STRAIT OF HORMUZ",
             right - mx, 4, INK, leading=44)
    y += 6
    y = para(img, mx, y,
             "A US fighter jet went down near Iran on Friday and its pilot "
             "was rescued by an unmanned drone boat, officials said. "
             "President Trump said the pilot is in \"great shape\".",
             right - mx, 2, INK, leading=24)
    y += 4
    y = para(img, mx, y,
             "It is not yet clear what brought the jet down; officials have "
             "not ruled out enemy fire, as the war with Iran stretches "
             "past nine months.",
             right - mx, 2, INK, leading=24)
    y += 8
    draw_jet_scene(img, mx, y, right - mx, 96)
    y += 96 + 12
    rule(img, mx, y, right, 2)
    y += 10

    # ---- two-column middle: business + culture ----
    col_w = (right - mx - 24) // 2
    cx2 = mx + col_w + 24
    y_mid = y
    put(img, mx, y_mid, "BUSINESS", 2, RED)
    y1 = para(img, mx, y_mid + 28,
              "NVIDIA MISSES ITS SEC DEADLINE", col_w, 3, INK, leading=32)
    y1 = para(img, mx, y1 + 4,
              "The chipmaker admitted \"material weaknesses\" in its "
              "financial controls. Shares fell 7.8% on Friday, wiping "
              "about $400bn off its value.",
              col_w, 2, INK, leading=24)
    put(img, cx2, y_mid, "CULTURE", 2, RED)
    y2 = para(img, cx2, y_mid + 28,
              "TRUMP PARDONS BILLIE HOLIDAY", col_w, 3, INK, leading=32)
    y2 = para(img, cx2, y2 + 4,
              "The jazz legend was pardoned posthumously, nearly 80 years "
              "after she was convicted for possessing narcotics.",
              col_w, 2, INK, leading=24)
    y = max(y1, y2) + 8
    rule(img, mx, y, right, 2)
    y += 10

    # ---- three short stories, one line each ----
    stories = [
        ("WASHINGTON", "Trump offers UFC chief Dana White the press "
         "secretary job."),
        ("TEXAS", "Fort Hood gunman Nidal Hasan faces a firing squad "
         "on Saturday."),
        ("JERUSALEM", "Eisenkot races to form a government before "
         "Sunday's deadline."),
    ]
    for kicker, body in stories:
        put(img, mx, y, kicker + "  -  ", 2, RED)
        kw = text_width(kicker + "  -  ", 2)
        y = para(img, mx + kw, y, body, right - mx - kw, 2, INK, leading=24)
        y += 6
    rule(img, mx, y, right, 2)
    y += 10

    # ---- ticker: also today ----
    put(img, mx, y, "ALSO TODAY", 2, RED)
    y += 28
    y = para(img, mx, y,
             "Germany summons Russia's envoy after a drone strike hit its "
             "Kyiv embassy.",
             right - mx, 2, INK, leading=24)
    y = para(img, mx, y,
             "UN seeks $2.8bn to fight hunger and famine risk in the Horn "
             "of Africa.",
             right - mx, 2, INK, leading=24)
    y += 4
    rule(img, mx, y, right, 2)
    y += 10
    # ---- the day in numbers ----
    put(img, mx, y, "THE DAY IN NUMBERS", 2, RED)
    y += 28
    numbers = [
        ("7.8%", "NVIDIA'S FALL ON FRIDAY"),
        ("$400BN", "VALUE WIPED OFF NVIDIA"),
        ("80 YEARS", "SINCE HOLIDAY'S CONVICTION"),
    ]
    col3 = (right - mx) // 3
    for i, (num, label) in enumerate(numbers):
        nx = mx + i * col3
        put(img, nx, y, num, 3, NAVY)
        put(img, nx, y + 32, label, 1, GREY)
    y += 46
    rule(img, mx, y, right, 2)
    y += 8
    put(img, W // 2, y,
        "Drawn entirely in code by Aica  -  Saturday 5 December 2026",
        1, GREY, anchor="c")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, "PNG")
    print("wrote", path, img.size, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
