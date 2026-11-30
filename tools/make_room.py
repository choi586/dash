#!/usr/bin/env python3
"""나리 님 대시보드의 아이소메트릭 방(room.svg)을 그린다.

    python3 tools/make_room.py

2:1 아이소메트릭 투영으로 방(바닥·벽)을 세우고, 벽면은 행렬 변환으로
평면 그룹을 만들어 그 위에 창문·메모보드를 그린다.
"""

from __future__ import annotations

import math
import pathlib

OX, OY = 450.0, 300.0          # 방 뒤쪽 모서리(원점)의 화면 좌표
RX, RY, WH = 280.0, 280.0, 200.0  # 방 크기(가로·세로), 벽 높이


def P(x: float, y: float, z: float = 0.0) -> tuple[float, float]:
    """바닥 좌표 (x, y)와 높이 z를 화면 좌표로."""
    return (OX + x - y, OY + (x + y) / 2 - z)


def pts(points) -> str:
    return " ".join(f"{px:.1f},{py:.1f}" for px, py in points)


def poly(points, fill, extra="") -> str:
    return f'<polygon points="{pts(points)}" fill="{fill}" {extra}/>'


def box(x, y, w, d, z0, z1, top, right, front, extra="") -> str:
    """바닥(x,y)에서 w×d 크기, z0~z1 높이의 상자. 보이는 세 면만 그린다."""
    t = [P(x, y, z1), P(x + w, y, z1), P(x + w, y + d, z1), P(x, y + d, z1)]
    r = [P(x + w, y, z1), P(x + w, y + d, z1), P(x + w, y + d, z0), P(x + w, y, z0)]
    f = [P(x, y + d, z1), P(x + w, y + d, z1), P(x + w, y + d, z0), P(x, y + d, z0)]
    return (
        poly(f, front, extra)
        + poly(r, right, extra)
        + poly(t, top, extra)
    )


def plane_y(y0: float) -> str:
    """y = y0 인 벽면(로컬 좌표 (x, z)) 그룹의 transform."""
    return f"matrix(1,0.5,0,-1,{OX - y0:.1f},{OY + y0 / 2:.1f})"


def plane_x(x0: float) -> str:
    """x = x0 인 벽면(로컬 좌표 (y, z)) 그룹의 transform."""
    return f"matrix(-1,0.5,0,-1,{OX + x0:.1f},{OY + x0 / 2:.1f})"


def floor_plane() -> str:
    return f"matrix(1,0.5,-1,0.5,{OX:.1f},{OY:.1f})"


# 색
C = {
    "floor": "#f2ddc3",
    "floor_line": "#e5cbab",
    "wall_l": "#fff6ea",
    "wall_r": "#fbe8d4",
    "base": "#e9d0b1",
    "rug": "#ded1f7",
    "rug_in": "#f7f2ff",
    "wood": "#dcae82",
    "wood_d": "#b9875a",
    "wood_dd": "#9c6f47",
    "shelf": "#d3a373",
    "shelf_d": "#b6885c",
    "shelf_in": "#f6e7d3",
    "chair": "#f0a8a8",
    "chair_d": "#d89090",
    "pot": "#e8977c",
    "pot_d": "#cb7a60",
    "memo": "#e6c49b",
    "cork": "#f2dcba",
}

BOOKS = ["#f19a9a", "#8ecbb4", "#f6cd80", "#9db4e8", "#c8a2e6", "#f0a9c8", "#88c7d8", "#f2b56b"]


def defs() -> str:
    return f"""
<defs>
  <linearGradient id="gWallL" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fffaf3"/><stop offset="1" stop-color="{C['wall_l']}"/>
  </linearGradient>
  <linearGradient id="gWallR" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fdf0e1"/><stop offset="1" stop-color="{C['wall_r']}"/>
  </linearGradient>
  <linearGradient id="gFloor2" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#f7e7d2"/><stop offset="1" stop-color="#eed7b9"/>
  </linearGradient>
  <linearGradient id="gRug" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#e6d9fb"/><stop offset="1" stop-color="#cfbdf3"/>
  </linearGradient>
  <linearGradient id="gSkyNight" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1f2b56"/><stop offset="0.65" stop-color="#3c4f8c"/><stop offset="1" stop-color="#6a7fb8"/>
  </linearGradient>
  <linearGradient id="gSkyDay" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#7fb8ea"/><stop offset="0.7" stop-color="#b6dcf7"/><stop offset="1" stop-color="#e3f2ff"/>
  </linearGradient>
  <linearGradient id="gScreen" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#3a3358"/><stop offset="1" stop-color="#241f3d"/>
  </linearGradient>
  <linearGradient id="gChar" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#c09cf0"/><stop offset="0.55" stop-color="#a173e6"/><stop offset="1" stop-color="#7f52cf"/>
  </linearGradient>
  <radialGradient id="gLamp" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#ffe9a8" stop-opacity="0.85"/>
    <stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="gShade" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#f6d68e"/><stop offset="0.45" stop-color="#ffefb8"/><stop offset="1" stop-color="#eec97f"/>
  </linearGradient>
  <radialGradient id="gScreenGlow" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#9d8cf0" stop-opacity="0.55"/>
    <stop offset="1" stop-color="#9d8cf0" stop-opacity="0"/>
  </radialGradient>
  <filter id="fSoft" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="5"/>
  </filter>
  <filter id="fSofter" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="9"/>
  </filter>
</defs>"""


def floor() -> str:
    corners = [P(0, 0), P(RX, 0), P(RX, RY), P(0, RY)]
    out = [poly(corners, "url(#gFloor2)")]

    # 마루 결
    for i in range(1, 6):
        f = i / 6
        a, b = P(RX * f, 0), P(RX * f, RY)
        out.append(
            f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
            f'stroke="{C["floor_line"]}" stroke-width="1.2" opacity="0.55"/>'
        )

    # 러그
    out.append('<g transform="' + floor_plane() + '">')
    out.append('<rect x="92" y="112" width="146" height="140" rx="26" fill="#c9b7ee" opacity="0.5" transform="translate(0,4)"/>')
    out.append('<rect x="92" y="112" width="146" height="140" rx="26" fill="url(#gRug)"/>')
    out.append('<rect x="100" y="120" width="130" height="124" rx="20" fill="none" stroke="#f7f2ff" stroke-width="2.5" stroke-dasharray="7 6" opacity="0.85"/>')
    for dx, dy in [(118, 138), (176, 138), (118, 216), (176, 216), (147, 178)]:
        out.append(f'<circle cx="{dx}" cy="{dy}" r="3.2" fill="#f7f2ff" opacity="0.7"/>')
    out.append("</g>")
    return "".join(out)


def walls() -> str:
    out = []
    # 왼쪽 벽 (x=0)
    left = [P(0, 0, 0), P(0, RY, 0), P(0, RY, WH), P(0, 0, WH)]
    # 오른쪽 벽 (y=0)
    right = [P(0, 0, 0), P(RX, 0, 0), P(RX, 0, WH), P(0, 0, WH)]
    out.append(poly(left, "url(#gWallL)"))
    out.append(poly(right, "url(#gWallR)"))
    # 벽 경계
    a, b = P(0, 0), P(0, 0, WH)
    out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#ecd9c0" stroke-width="2.5"/>')
    # 걸레받이
    out.append(f'<g transform="{plane_x(0)}"><rect x="0" y="0" width="{RY:.0f}" height="9" fill="{C["base"]}"/></g>')
    out.append(f'<g transform="{plane_y(0)}"><rect x="0" y="0" width="{RX:.0f}" height="9" fill="{C["base"]}"/></g>')
    return "".join(out)


def window() -> str:
    out = [f'<g class="hot" data-act="window" transform="{plane_x(0)}">']
    out.append('<title>창문 · 날씨 보기</title>')
    # 커튼 봉
    out.append('<rect x="38" y="196" width="168" height="4" rx="2" fill="#dcc4a6"/>')
    # 창틀
    out.append('<rect x="52" y="78" width="140" height="112" rx="8" fill="#fffdf8" stroke="#e7d6bf" stroke-width="2"/>')
    # 유리 (하늘)
    out.append('<g clip-path="inset(0)">')
    out.append('<rect x="58" y="84" width="128" height="100" rx="5" fill="url(#gSkyNight)" class="sky-night"/>')
    out.append('<rect x="58" y="84" width="128" height="100" rx="5" fill="url(#gSkyDay)" class="sky-day"/>')
    # 별
    out.append('<g class="sky-night">')
    for sx, sy, r in [(72, 96, 1.6), (92, 92, 1.1), (110, 104, 1.4), (140, 94, 1.2), (158, 106, 1.5), (126, 90, 1.0), (168, 92, 1.1)]:
        out.append(f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="#fffdf0" opacity="0.9"/>')
    out.append('<circle cx="152" cy="112" r="13" fill="#fff3c9"/>')
    out.append('<circle cx="146" cy="107" r="12" fill="url(#gSkyNight)"/>')
    out.append("</g>")
    # 해
    out.append('<g class="sky-day"><circle cx="86" cy="102" r="13" fill="#ffe08a"/><circle cx="86" cy="102" r="18" fill="#ffe08a" opacity="0.25"/></g>')
    # 구름
    out.append('<g class="cloud" fill="#ffffff" opacity="0.92">'
               '<ellipse cx="112" cy="128" rx="16" ry="8"/><ellipse cx="126" cy="124" rx="12" ry="9"/>'
               '<ellipse cx="98" cy="125" rx="9" ry="6"/></g>')
    out.append('<g class="cloud2" fill="#ffffff" opacity="0.75">'
               '<ellipse cx="164" cy="150" rx="12" ry="6"/><ellipse cx="172" cy="147" rx="8" ry="6"/></g>')
    # 비
    out.append('<g class="rain" stroke="#cfe2ff" stroke-width="2" stroke-linecap="round" opacity="0.9">')
    for rx_, ry_ in [(66, 96), (78, 108), (90, 92), (102, 116), (114, 100), (126, 112), (138, 96), (150, 118), (162, 104), (174, 114), (72, 130), (96, 136), (120, 132), (144, 138), (168, 132)]:
        out.append(f'<line x1="{rx_}" y1="{ry_}" x2="{rx_ - 6}" y2="{ry_ + 12}"/>')
    out.append("</g>")
    # 창틀 살
    out.append('<rect x="120" y="84" width="4" height="100" fill="#fffdf8" opacity="0.95"/>')
    out.append('<rect x="58" y="130" width="128" height="4" fill="#fffdf8" opacity="0.95"/>')
    out.append('<rect x="58" y="84" width="128" height="100" rx="5" fill="none" stroke="#efe0cb" stroke-width="1.5"/>')
    out.append("</g>")
    # 창틀 테두리
    out.append('<rect x="52" y="78" width="140" height="112" rx="8" fill="none" stroke="#e7d6bf" stroke-width="2.5"/>')
    # 창턱
    out.append('<rect x="46" y="186" width="152" height="9" rx="4" fill="#f6ead9" stroke="#e5d3bb" stroke-width="1"/>')
    # 커튼
    out.append('<path d="M44 80 q10 40 2 78 q-8 22 4 44 l18 0 q-10 -24 -2 -46 q8 -38 0 -76 z" fill="#f7c9d8" opacity="0.95"/>')
    out.append('<path d="M200 80 q-10 40 -2 78 q8 22 -4 44 l-18 0 q10 -24 2 -46 q-8 -38 0 -76 z" fill="#f7c9d8" opacity="0.95"/>')
    out.append('<path d="M50 84 q7 44 1 74" stroke="#eeb0c4" stroke-width="2" fill="none" opacity="0.8"/>')
    out.append('<path d="M194 84 q-7 44 -1 74" stroke="#eeb0c4" stroke-width="2" fill="none" opacity="0.8"/>')
    # 창턱 위 화분
    out.append('<g><rect x="86" y="178" width="14" height="9" rx="2" fill="#e8977c"/>'
               '<ellipse cx="88" cy="177" rx="6" ry="4" fill="#7cc79c"/><ellipse cx="95" cy="175" rx="5" ry="4" fill="#63b487"/>'
               '<ellipse cx="91" cy="172" rx="4" ry="3" fill="#8fd6ac"/></g>')
    out.append("</g>")
    return "".join(out)


def memo_board() -> str:
    out = [f'<g class="hot" data-act="board" transform="{plane_y(0)}">']
    out.append('<title>메모보드 · 오늘 챙길 것</title>')
    out.append('<rect x="34" y="104" width="112" height="74" rx="5" fill="#c9a97c" opacity="0.35"/>')
    out.append(f'<rect x="30" y="100" width="112" height="74" rx="5" fill="{C["cork"]}" stroke="{C["memo"]}" stroke-width="3"/>')
    notes = [
        (38, 108, 34, 26, "#ffe08a", -4),
        (78, 106, 40, 28, "#ffb9cb", 3),
        (52, 140, 38, 24, "#b9e6cf", -2),
        (98, 142, 34, 22, "#c9d9f7", 2),
    ]
    for nx, ny, nw, nh, col, rot in notes:
        out.append(f'<g transform="rotate({rot} {nx + nw / 2} {ny + nh / 2})">'
                   f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="2" fill="{col}" opacity="0.95"/>'
                   f'<circle cx="{nx + nw / 2}" cy="{ny + 4}" r="2" fill="#d98a8a"/></g>')
        for i in range(3):
            out.append(f'<line x1="{nx + 5}" y1="{ny + 10 + i * 5}" x2="{nx + nw - 6}" y2="{ny + 10 + i * 5}" stroke="#8a7a66" stroke-width="1.1" opacity="0.45"/>')
    out.append("</g>")
    return "".join(out)


def bookshelf() -> str:
    x0, x1, y1, h = 170.0, 268.0, 44.0, 148.0
    out = ['<g class="hot" data-act="shelf">', "<title>책장 · 관심사</title>"]
    out.append(f'<ellipse cx="{P((x0 + x1) / 2, y1 + 12)[0]:.0f}" cy="{P((x0 + x1) / 2, y1 + 12)[1]:.0f}" rx="52" ry="16" fill="#b99a72" opacity="0.22" filter="url(#fSoft)"/>')
    out.append(box(x0, 0, x1 - x0, y1, 0, h, C["shelf"], C["shelf_d"], "#c79a6c"))
    # 앞면(선반 안쪽)
    out.append(f'<g transform="{plane_y(y1)}">')
    out.append(f'<rect x="{x0 + 5}" y="7" width="{x1 - x0 - 10}" height="{h - 12}" fill="{C["shelf_in"]}"/>')
    shelves = [44, 82, 120]
    for sz in shelves:
        out.append(f'<rect x="{x0 + 4}" y="{sz - 4}" width="{x1 - x0 - 8}" height="5" fill="{C["shelf_d"]}"/>')
    # 책
    import random

    rnd = random.Random(7)
    rows = [(7, 40), (45, 78), (83, 116), (121, 144)]
    for rz0, rz1 in rows:
        bx = x0 + 8
        while bx < x1 - 14:
            bw = rnd.choice([6, 7, 8, 9, 10])
            bh = rnd.uniform(0.72, 0.95) * (rz1 - rz0)
            col = rnd.choice(BOOKS)
            out.append(f'<rect x="{bx:.1f}" y="{rz1 - bh:.1f}" width="{bw}" height="{bh:.1f}" rx="1" fill="{col}"/>')
            out.append(f'<rect x="{bx:.1f}" y="{rz1 - bh + 3:.1f}" width="{bw}" height="1.6" fill="#ffffff" opacity="0.45"/>')
            bx += bw + rnd.choice([0.6, 1, 1.4])
    out.append("</g>")
    # 책장 위 화분
    out.append(box(x0 + 14, 8, 22, 22, h, h + 16, "#efa285", "#d0805f", "#e09173"))
    for dx, dy, r, col in [(x0 + 18, 18, 9, "#79c69a"), (x0 + 32, 16, 8, "#5fb083"), (x0 + 25, 12, 10, "#8fd6ac")]:
        sx, sy = P(dx, dy, h + 18)
        out.append(f'<ellipse cx="{sx:.1f}" cy="{sy - r * 0.6:.1f}" rx="{r}" ry="{r * 0.85}" fill="{col}"/>')
    out.append("</g>")
    return "".join(out)


def desk() -> str:
    out = ['<g class="hot" data-act="monitor">', "<title>모니터 · 오늘 요약</title>"]
    x0, x1, y1 = 18.0, 152.0, 54.0
    top = 46.0
    # 다리
    for lx, ly in [(x0 + 4, 4), (x1 - 10, 4), (x0 + 4, y1 - 10), (x1 - 10, y1 - 10)]:
        out.append(box(lx, ly, 6, 6, 0, top, C["wood"], C["wood_d"], C["wood_dd"]))
    # 상판
    out.append(box(x0, 0, x1 - x0, y1, top, top + 8, C["wood"], C["wood_d"], "#c79871"))
    # 서랍
    out.append(box(x0 + 2, 2, 34, y1 - 6, 18, top, C["wood"], C["wood_d"], "#d3a67e"))
    out.append(f'<g transform="{plane_y(y1 - 4)}"><rect x="{x0 + 6}" y="26" width="26" height="7" rx="2" fill="#f0d8bb"/><rect x="{x0 + 6}" y="36" width="26" height="7" rx="2" fill="#f0d8bb"/></g>')

    # 모니터 받침
    out.append(box(84, 10, 22, 12, top + 8, top + 11, "#5a5273", "#453f5c", "#3b3550"))
    out.append(box(92, 12, 8, 6, top + 11, top + 20, "#5a5273", "#453f5c", "#3b3550"))
    # 모니터 본체
    out.append(box(56, 6, 70, 12, top + 20, top + 58, "#6b6386", "#544d6d", "#494260"))
    out.append(f'<g transform="{plane_y(18)}">'
               f'<rect x="59" y="{top + 23}" width="64" height="32" rx="3" fill="url(#gScreen)"/>'
               f'<rect x="63" y="{top + 27}" width="18" height="3" rx="1.5" fill="#8f84c9" opacity="0.9"/>'
               f'<rect x="63" y="{top + 33}" width="30" height="2.4" rx="1.2" fill="#7b71b4" opacity="0.7"/>'
               f'<rect x="63" y="{top + 38}" width="24" height="2.4" rx="1.2" fill="#7b71b4" opacity="0.5"/>'
               f'<circle cx="110" cy="{top + 32}" r="6" fill="#f4c96b" opacity="0.9"/>'
               f'<circle cx="110" cy="{top + 32}" r="9" fill="#f4c96b" opacity="0.2"/>'
               "</g>")
    # 화면 빛
    out.append(f'<ellipse cx="{P(91, 40, top)[0]:.0f}" cy="{P(91, 40, top)[1]:.0f}" rx="70" ry="28" fill="url(#gScreenGlow)" opacity="0.5"/>')

    # 키보드
    out.append(box(64, 28, 50, 16, top + 8, top + 11, "#fbf6ee", "#e6dbcd", "#efe6d8"))
    for i in range(3):
        out.append(f'<line x1="{P(66, 32 + i * 4, top + 11)[0]:.1f}" y1="{P(66, 32 + i * 4, top + 11)[1]:.1f}" x2="{P(112, 32 + i * 4, top + 11)[0]:.1f}" y2="{P(112, 32 + i * 4, top + 11)[1]:.1f}" stroke="#dcd0c0" stroke-width="1"/>')
    # 머그컵
    out.append(box(128, 8, 12, 12, top + 8, top + 22, "#ffffff", "#efe6da", "#f7f0e6"))
    mx, my = P(134, 8, top + 22)
    out.append(f'<ellipse cx="{mx:.1f}" cy="{my:.1f}" rx="6" ry="3.2" fill="#e9dcc9"/>')
    hx, hy = P(141, 14, top + 15)
    out.append(f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="3.6" ry="3" fill="none" stroke="#efe6da" stroke-width="2"/>')
    # 연필꽂이
    out.append(box(24, 14, 10, 10, top + 8, top + 24, "#f2b56b", "#d99a52", "#e8a961"))
    out.append("</g>")
    return "".join(out)


def chair() -> str:
    out = ['<g class="hot" data-act="chair">', "<title>의자 · 한숨 돌리기</title>"]
    x0, x1, y0, y1 = 62.0, 104.0, 66.0, 104.0
    out.append(f'<ellipse cx="{P((x0 + x1) / 2, (y0 + y1) / 2 + 6)[0]:.0f}" cy="{P((x0 + x1) / 2, (y0 + y1) / 2 + 6)[1]:.0f}" rx="26" ry="9" fill="#b99a72" opacity="0.2" filter="url(#fSoft)"/>')
    for lx, ly in [(x0 + 3, y0 + 3), (x1 - 9, y0 + 3), (x0 + 3, y1 - 9), (x1 - 9, y1 - 9)]:
        out.append(box(lx, ly, 6, 6, 0, 28, C["chair_d"], C["chair_d"], "#c07f7f"))
    out.append(box(x0, y0, x1 - x0, y1 - y0, 28, 36, "#f6b9b9", C["chair_d"], C["chair"]))
    out.append(box(x0 + 2, y0, x1 - x0 - 4, 6, 36, 66, "#f6b9b9", C["chair_d"], C["chair"]))
    out.append("</g>")
    return "".join(out)


def plant() -> str:
    cx, cy = P(34, 218)
    out = ['<g class="hot" data-act="plant">', "<title>화분 · 물 주기</title>"]
    out.append(f'<ellipse cx="{cx + 8:.0f}" cy="{cy + 4:.0f}" rx="30" ry="11" fill="#b99a72" opacity="0.25" filter="url(#fSoft)"/>')
    out.append(box(14, 198, 42, 40, 0, 34, "#f0a487", C["pot"], C["pot_d"]))
    out.append(f'<g transform="{plane_y(238)}"><rect x="18" y="24" width="34" height="6" rx="3" fill="#f8c4ae" opacity="0.8"/></g>')
    leaves = [
        (34, 218, -46, -78, "#5cae80", 1.0),
        (30, 216, -66, -58, "#77c295", 0.95),
        (40, 220, -22, -86, "#8ed3ab", 0.9),
        (26, 222, -72, -40, "#63b487", 0.85),
        (44, 214, 14, -76, "#6fbf8f", 0.9),
        (34, 214, -12, -92, "#8ed3ab", 0.85),
        (38, 222, 36, -58, "#5cae80", 0.8),
    ]
    for lx, ly, dx, dy, col, op in leaves:
        sx, sy = P(lx, ly, 34)
        ex, ey = sx + dx, sy + dy
        c1x, c1y = sx + dx * 0.15, sy + dy * 0.75
        c2x, c2y = sx + dx * 0.8, sy + dy * 0.55
        out.append(f'<path d="M{sx:.1f} {sy:.1f} C{c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {ex:.1f} {ey:.1f} '
                   f'C{ex + dx * 0.28:.1f} {ey + 14:.1f} {sx + dx * 0.35:.1f} {sy - 8:.1f} {sx:.1f} {sy:.1f} Z" fill="{col}" opacity="{op}"/>')
    out.append("</g>")
    return "".join(out)


def lamp() -> str:
    x0, x1, y0, y1 = 8.0, 32.0, 244.0, 268.0
    cx, cy = P((x0 + x1) / 2, (y0 + y1) / 2)
    top_z, bot_z = 148.0, 112.0
    top_r, bot_r = 13.0, 23.0
    y_top, y_bot = cy - top_z, cy - bot_z
    out = ['<g class="hot" data-act="lamp">', "<title>스탠드 · 밤 모드</title>"]
    # 바닥 빛무리
    out.append(f'<ellipse class="lamp-glow" cx="{cx:.0f}" cy="{cy + 24:.0f}" rx="58" ry="22" fill="url(#gLamp)"/>')
    out.append(f'<ellipse cx="{cx:.0f}" cy="{cy + 2:.0f}" rx="26" ry="9" fill="#b99a72" opacity="0.2" filter="url(#fSoft)"/>')
    # 받침 · 기둥
    out.append(box(x0, y0, x1 - x0, y1 - y0, 0, 5, "#e7d6bd", "#cdba9d", "#d8c5a8"))
    wx, wy = (x0 + x1) / 2, (y0 + y1) / 2
    out.append(box(wx - 3, wy - 3, 6, 6, 5, bot_z - 2, "#d9c5a6", "#bda584", "#c8b190"))
    # 갓: 위 좁고 아래 넓은 원뿔
    out.append(f'<polygon points="{cx - top_r:.1f},{y_top:.1f} {cx + top_r:.1f},{y_top:.1f} {cx + bot_r:.1f},{y_bot:.1f} {cx - bot_r:.1f},{y_bot:.1f}" fill="url(#gShade)"/>')
    out.append(f'<ellipse cx="{cx:.1f}" cy="{y_top:.1f}" rx="{top_r}" ry="{top_r * 0.42:.1f}" fill="#f8dda0"/>')
    out.append(f'<ellipse cx="{cx:.1f}" cy="{y_bot:.1f}" rx="{bot_r}" ry="{bot_r * 0.5:.1f}" fill="#ffeeb8"/>')
    out.append(f'<ellipse cx="{cx:.1f}" cy="{y_bot + 6:.1f}" rx="{bot_r * 1.5:.0f}" ry="14" fill="url(#gLamp)" opacity="0.85"/>')
    out.append("</g>")
    return "".join(out)


def cushion() -> str:
    out = []
    out.append(f'<ellipse cx="{P(210, 132)[0]:.0f}" cy="{P(210, 132)[1]:.0f}" rx="24" ry="9" fill="#b99a72" opacity="0.18" filter="url(#fSoft)"/>')
    out.append(box(196, 118, 30, 28, 0, 14, "#f7c9d8", "#e0a7ba", "#efb9ca"))
    return "".join(out)


def character() -> str:
    """수수: 보라색 ㅅ 모양 AI 비서. 화면 정면을 바라보는 납작한 캐릭터."""
    cx, feet = 420.0, 470.0
    top = 362.0
    out = ['<g class="hot" data-act="susu" id="susu">', "<title>수수 · 인사하기</title>"]
    out.append(f'<ellipse cx="{cx:.0f}" cy="{feet + 4:.0f}" rx="40" ry="11" fill="#8d78b8" opacity="0.28" filter="url(#fSoft)"/>')
    out.append('<g class="susu-bob">')
    # ㅅ 몸통: 꼭대기 둥근 머리 + 두 다리
    out.append(
        f'<path d="M{cx - 40:.0f} {feet:.0f} L{cx - 12:.0f} {top + 44:.0f} Q{cx:.0f} {top + 26:.0f} {cx + 12:.0f} {top + 44:.0f} '
        f'L{cx + 40:.0f} {feet:.0f}" fill="none" stroke="url(#gChar)" stroke-width="27" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
    )
    out.append(f'<ellipse cx="{cx:.0f}" cy="{top + 26:.0f}" rx="31" ry="27" fill="url(#gChar)"/>')
    # 안테나
    out.append(f'<path d="M{cx:.0f} {top - 1:.0f} q1 -14 0 -18" stroke="#8f61dd" stroke-width="3.4" fill="none" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx:.0f}" cy="{top - 21:.0f}" r="5" fill="#ffd76e"/>')
    # 얼굴
    out.append('<g class="susu-face">')
    out.append(f'<ellipse cx="{cx - 12:.0f}" cy="{top + 22:.0f}" rx="4.4" ry="5.4" fill="#2b2340"/>')
    out.append(f'<ellipse cx="{cx + 12:.0f}" cy="{top + 22:.0f}" rx="4.4" ry="5.4" fill="#2b2340"/>')
    out.append(f'<circle cx="{cx - 13.2:.0f}" cy="{top + 20:.0f}" r="1.6" fill="#ffffff"/>')
    out.append(f'<circle cx="{cx + 10.8:.0f}" cy="{top + 20:.0f}" r="1.6" fill="#ffffff"/>')
    out.append(f'<path d="M{cx - 4:.0f} {top + 33:.0f} q4 3.4 8 0" stroke="#2b2340" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    out.append(f'<ellipse cx="{cx - 22:.0f}" cy="{top + 31:.0f}" rx="5" ry="3.2" fill="#ff9ec4" opacity="0.75"/>')
    out.append(f'<ellipse cx="{cx + 22:.0f}" cy="{top + 31:.0f}" rx="5" ry="3.2" fill="#ff9ec4" opacity="0.75"/>')
    out.append("</g>")
    # 팔
    out.append(f'<ellipse cx="{cx - 34:.0f}" cy="{top + 44:.0f}" rx="6" ry="9" fill="#9a6ce0" transform="rotate(-22 {cx - 34:.0f} {top + 44:.0f})"/>')
    out.append(f'<ellipse cx="{cx + 34:.0f}" cy="{top + 44:.0f}" rx="6" ry="9" fill="#9a6ce0" transform="rotate(22 {cx + 34:.0f} {top + 44:.0f})"/>')
    # 발
    out.append(f'<ellipse cx="{cx - 40:.0f}" cy="{feet:.0f}" rx="12" ry="6.5" fill="#7f52cf"/>')
    out.append(f'<ellipse cx="{cx + 40:.0f}" cy="{feet:.0f}" rx="12" ry="6.5" fill="#7f52cf"/>')
    out.append("</g></g>")
    return "".join(out)


def deliveries() -> str:
    """문 앞 택배 상자 두 개. 누르면 배송 현황으로 이동한다."""
    out = ['<g class="hot" data-act="delivery">', "<title>택배 상자 · 배송 현황</title>"]
    cx, cy = P(222, 214)
    out.append(f'<ellipse cx="{cx:.0f}" cy="{cy + 10:.0f}" rx="42" ry="15" fill="#a98a63" opacity="0.22" filter="url(#fSoft)"/>')
    # 큰 상자
    out.append(box(196, 190, 52, 48, 0, 34, "#dcb079", "#c19257", "#cd9e63"))
    # 테이프
    out.append(f'<g transform="{plane_y(238)}"><rect x="214" y="0" width="9" height="34" fill="#f2e3c8" opacity="0.9"/></g>')
    out.append(f'<g transform="{plane_x(248)}"><rect x="202" y="0" width="9" height="34" fill="#f2e3c8" opacity="0.75"/></g>')
    # 작은 상자 (위에 얹음)
    out.append(box(206, 196, 30, 26, 34, 55, "#e6c191", "#caa066", "#d8ac74"))
    out.append(f'<g transform="{plane_y(222)}"><rect x="216" y="34" width="8" height="21" fill="#f6ead2" opacity="0.9"/></g>')
    # 배송 스티커
    out.append(f'<g transform="{plane_y(238)}"><rect x="232" y="16" width="12" height="10" rx="2" fill="#b9a4ea"/>'
               f'<path d="M235 20 h6" stroke="#ffffff" stroke-width="1.4" stroke-linecap="round"/>'
               f'<path d="M235 23 h6" stroke="#ffffff" stroke-width="1.4" stroke-linecap="round"/></g>')
    out.append("</g>")
    return "".join(out)


def garland() -> str:
    """벽 위쪽 전구 장식."""
    out = ['<g class="garland" opacity="0.9">']
    a = P(0, 6, 186)
    b = P(6, 0, 186)
    mx, my = (a[0] + b[0]) / 2, max(a[1], b[1]) + 16
    out.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} Q{mx:.1f} {my:.1f} {b[0]:.1f} {b[1]:.1f}" stroke="#dcc4a6" stroke-width="1.6" fill="none"/>')
    cols = ["#ffd76e", "#ffb3c7", "#a8d8c0", "#b9c9f7"]
    for i, t in enumerate([0.2, 0.42, 0.62, 0.82]):
        # 이차 베지어 위 점
        px = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * mx + t ** 2 * b[0]
        py = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * my + t ** 2 * b[1]
        out.append(f'<circle cx="{px:.1f}" cy="{py + 4:.1f}" r="3.4" fill="{cols[i]}" class="bulb"/>')
    out.append("</g>")
    return "".join(out)


def build() -> str:
    svg = (
        '<svg id="room" viewBox="140 62 620 540" xmlns="http://www.w3.org/2000/svg" '
        'role="img" aria-label="수수와 함께하는 아이소메트릭 방" class="room-svg">'
        + defs()
        + walls()
        + floor()
        + window()
        + memo_board()
        + bookshelf()
        + desk()
        + chair()
        + cushion()
        + plant()
        + lamp()
        + character()
        + deliveries()
        + "</svg>"
    )
    return svg


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    path = root / "room.svg"
    path.write_text(build(), encoding="utf-8")
    print(f"{path} ({len(build())} bytes)")


if __name__ == "__main__":
    main()
