#!/usr/bin/env python3
"""홈 화면 아이콘(수수: 보라색 ㅅ)을 PNG로 그린다."""

from __future__ import annotations

import pathlib

from PIL import Image, ImageDraw

BASE = 1024


def gradient(size: int) -> Image.Image:
    top = (169, 126, 232)
    bottom = (116, 70, 196)
    img = Image.new("RGB", (size, size), top)
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / max(1, size - 1)
        col = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (size, y)], fill=col)
    return img


def draw_susu(size: int, scale: float = 1.0, bg: bool = True) -> Image.Image:
    ss = 4  # 슈퍼샘플링
    s = size * ss
    img = gradient(s).convert("RGBA") if bg else Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    k = s / BASE * scale
    cx = s / 2

    def p(x, y):
        return (cx + (x - 512) * k, s / 2 + (y - 512) * k)

    width = int(132 * k)
    head = p(512, 398)
    hr = 104 * k
    left = p(330, 790)
    right = p(694, 790)

    for a, b in ((p(470, 452), left), (p(554, 452), right)):
        d.line([a, b], fill=(255, 251, 244, 255), width=width)
        r = width / 2
        for pt in (b,):
            d.ellipse([pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r], fill=(255, 251, 244, 255))
    d.ellipse([head[0] - hr, head[1] - hr, head[0] + hr, head[1] + hr], fill=(255, 251, 244, 255))

    # 안테나
    d.line([p(512, 300), p(512, 250)], fill=(255, 251, 244, 255), width=int(15 * k))
    r = 33 * k
    ax, ay = p(512, 220)
    d.ellipse([ax - r, ay - r, ax + r, ay + r], fill=(255, 215, 110, 255))

    # 눈
    for dx in (-40, 40):
        ex, ey = p(512 + dx, 396)
        r1 = 15 * k
        d.ellipse([ex - r1, ey - r1, ex + r1, ey + r1], fill=(96, 60, 160, 255))
    # 입
    mx, my = p(512, 440)
    d.arc([mx - 22 * k, my - 18 * k, mx + 22 * k, my + 16 * k], 20, 160, fill=(96, 60, 160, 255), width=int(9 * k))

    return img.resize((size, size), Image.LANCZOS)


def rounded(img: Image.Image, radius_ratio: float = 0.22) -> Image.Image:
    mask = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(mask)
    r = int(min(img.size) * radius_ratio)
    d.rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], radius=r, fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    icons = root / "icons"
    icons.mkdir(exist_ok=True)

    # 애플 터치 아이콘: iOS가 모서리를 깎으므로 꽉 찬 사각형
    draw_susu(180).save(icons / "apple-touch-icon.png")
    draw_susu(192).save(icons / "icon-192.png")
    draw_susu(512).save(icons / "icon-512.png")
    draw_susu(1024).save(icons / "icon-1024.png")
    # maskable: 안전 영역을 위해 여백을 두고 축소
    draw_susu(512, scale=0.76).save(icons / "icon-512-maskable.png")
    # 파비콘
    draw_susu(64).save(icons / "favicon.png")
    # og:image 겸 안내용 둥근 아이콘
    rounded(draw_susu(400), 0.24).save(icons / "icon-rounded.png")

    print("icons:", ", ".join(sorted(f.name for f in icons.iterdir())))


if __name__ == "__main__":
    main()
