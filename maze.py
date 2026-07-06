"""
maze.py  --  ตัวสร้างเขาวงกต (Maze Generator) สำหรับเกม "หนูหาชีส"
================================================================

โจทย์ขั้นที่ 1: สร้างเขาวงกต
- ตาราง 30 x 30 ช่อง  (ช่องละ 16 cm  ->  ตัวหนู <= 16x16 cm อยู่พอดี 1 ช่อง)
- มีจุดเข้า (START) 1 จุด และจุดออก (EXIT) 1 จุด
- จุดเข้ากับจุดออก "ต้องเดินถึงกันได้เสมอ"
- เส้นทางเฉลยต้องมีจุดตัดสินใจ (แยกทาง) >= 5 จุด  ("computation" >= 5 ครั้ง)

วิธีการ: ใช้อัลกอริทึม Recursive Backtracker สร้าง "perfect maze"
        ซึ่งการันตีว่าทุกช่องเชื่อมถึงกันหมด (มีทางเดินเดียวระหว่างสองช่องใด ๆ)
        => จุดเข้า-ออกถึงกันได้ 100% เสมอ
"""

import sys
import io
import random
from collections import deque

# บังคับให้ terminal บน Windows แสดงภาษาไทยได้ (UTF-8)
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# ---------------------------------------------------------------------------
# ค่าคงที่ของเกม
# ---------------------------------------------------------------------------
COLS = 30          # จำนวนช่องแนวนอน
ROWS = 30          # จำนวนช่องแนวตั้ง
CELL_CM = 16       # ขนาดช่องละ 16 cm

# ทิศทาง 4 ทิศ  (dr, dc)  พร้อมชื่อกำแพงที่กั้นระหว่าง 2 ช่อง
N, E, S, W = "N", "E", "S", "W"
DIRS = {
    N: (-1, 0),
    E: (0, 1),
    S: (1, 0),
    W: (0, -1),
}
OPPOSITE = {N: S, S: N, E: W, W: E}


class Maze:
    """เก็บโครงสร้างเขาวงกต: แต่ละช่องรู้ว่ากำแพงด้านไหน 'เปิด' (เดินผ่านได้)"""

    def __init__(self, rows=ROWS, cols=COLS, seed=None):
        self.rows = rows
        self.cols = cols
        self.rng = random.Random(seed)

        # open[r][c] = เซตของทิศที่ 'เปิด' (ทะลุไปช่องข้าง ๆ ได้)
        # เริ่มต้นทุกช่องปิดหมด
        self.open = [[set() for _ in range(cols)] for _ in range(rows)]

        # จุดเข้า-ออก (แถว, คอลัมน์)
        self.start = (0, 0)                     # มุมบนซ้าย
        self.exit = (rows - 1, cols - 1)        # มุมล่างขวา

        self._carve()

    # -------------------------------------------------------------------
    # สร้างทางเดินด้วย Recursive Backtracker (แบบ stack ไม่ใช้ recursion จริง)
    # -------------------------------------------------------------------
    def _carve(self):
        visited = [[False] * self.cols for _ in range(self.rows)]
        stack = [self.start]
        visited[self.start[0]][self.start[1]] = True

        while stack:
            r, c = stack[-1]
            # หาช่องเพื่อนบ้านที่ยังไม่เคยไป
            neighbours = []
            for d, (dr, dc) in DIRS.items():
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols and not visited[nr][nc]:
                    neighbours.append((d, nr, nc))

            if neighbours:
                d, nr, nc = self.rng.choice(neighbours)
                # ทุบกำแพงระหว่างช่องปัจจุบันกับช่องใหม่
                self.open[r][c].add(d)
                self.open[nr][nc].add(OPPOSITE[d])
                visited[nr][nc] = True
                stack.append((nr, nc))
            else:
                stack.pop()   # ตัน -> ถอยหลัง (backtrack)

    # -------------------------------------------------------------------
    # เดินได้ไหมจากช่อง (r,c) ไปทิศ d ?
    # -------------------------------------------------------------------
    def can_move(self, r, c, d):
        return d in self.open[r][c]

    # -------------------------------------------------------------------
    # หาเส้นทางสั้นสุดจาก start ไป exit ด้วย BFS
    # คืนค่า: list ของช่อง [(r,c), ...]  (ว่าง = ไปไม่ถึง)
    # -------------------------------------------------------------------
    def solve(self):
        start, goal = self.start, self.exit
        prev = {start: None}
        q = deque([start])
        while q:
            cur = q.popleft()
            if cur == goal:
                break
            r, c = cur
            for d in self.open[r][c]:
                dr, dc = DIRS[d]
                nxt = (r + dr, c + dc)
                if nxt not in prev:
                    prev[nxt] = cur
                    q.append(nxt)

        if goal not in prev:
            return []

        # ย้อนรอยทาง
        path = []
        node = goal
        while node is not None:
            path.append(node)
            node = prev[node]
        path.reverse()
        return path

    # -------------------------------------------------------------------
    # นับ "จุดตัดสินใจ" บนเส้นทางเฉลย = ช่องที่มีทางแยกมากกว่า 2 ทาง
    # (ช่องที่มีทางเปิด >= 3 ทาง แปลว่าหนูต้องเลือก = 1 computation)
    # -------------------------------------------------------------------
    def decision_points(self, path):
        count = 0
        for (r, c) in path:
            if len(self.open[r][c]) >= 3:
                count += 1
        return count

    # -------------------------------------------------------------------
    # แสดงผลเป็นตัวอักษรในเทอร์มินัล  (S=เข้า, E=ออก/ชีส)
    # -------------------------------------------------------------------
    def to_ascii(self):
        lines = []
        lines.append("+" + "---+" * self.cols)   # ขอบบน
        for r in range(self.rows):
            row_top = "|"
            row_bot = "+"
            for c in range(self.cols):
                if (r, c) == self.start:
                    cell = " S "
                elif (r, c) == self.exit:
                    cell = " E "
                else:
                    cell = "   "
                right = " " if E in self.open[r][c] else "|"    # กำแพงขวา
                row_top += cell + right
                bottom = "   " if S in self.open[r][c] else "---"  # กำแพงล่าง
                row_bot += bottom + "+"
            lines.append(row_top)
            lines.append(row_bot)
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# สร้างเขาวงกตที่ผ่านเงื่อนไข (แก้ได้จริง + จุดตัดสินใจ >= 5)
# ---------------------------------------------------------------------------
def generate_maze(min_decisions=5, seed=None, max_tries=100):
    base = seed if seed is not None else random.randrange(1 << 30)
    m = path = None
    for i in range(max_tries):
        m = Maze(seed=base + i)
        path = m.solve()
        if path and m.decision_points(path) >= min_decisions:
            return m, path
    return m, path   # เผื่อไว้ (แทบเป็นไปไม่ได้ที่จะมาถึงตรงนี้)


# ---------------------------------------------------------------------------
# วาดรูปด้วย matplotlib (ถ้าติดตั้งไว้)  + บันทึกเป็นไฟล์ภาพ
def draw_mouse_icon(ax, x, y, size=0.8):
    """วาดรูปหนูอย่างง่ายด้วย patches (ไม่พึ่งฟอนต์ emoji)"""
    from matplotlib.patches import Ellipse, Circle
    from matplotlib.lines import Line2D

    s = size
    body_color = "#b5651d"
    ear_color = "#f3c9c0"

    # หาง (เส้นโค้งเล็ก ๆ ด้านหลัง)
    ax.add_line(Line2D([x - 0.05 * s, x - 0.55 * s],
                        [y - 0.05 * s, y + 0.15 * s],
                        color=body_color, lw=2.2, zorder=4))
    # ตัว
    ax.add_patch(Ellipse((x, y), width=0.62 * s, height=0.46 * s,
                          facecolor=body_color, edgecolor="black",
                          lw=0.8, zorder=5))
    # หู 2 ข้าง
    ax.add_patch(Circle((x - 0.2 * s, y + 0.28 * s), radius=0.14 * s,
                         facecolor=ear_color, edgecolor="black", lw=0.6, zorder=5))
    ax.add_patch(Circle((x + 0.2 * s, y + 0.28 * s), radius=0.14 * s,
                         facecolor=ear_color, edgecolor="black", lw=0.6, zorder=5))
    # จมูก/ตา
    ax.add_patch(Circle((x + 0.26 * s, y - 0.02 * s), radius=0.045 * s,
                         facecolor="black", zorder=6))
    ax.add_patch(Circle((x + 0.08 * s, y + 0.06 * s), radius=0.03 * s,
                         facecolor="black", zorder=6))


def draw_cheese_icon(ax, x, y, size=0.8):
    """วาดรูปชีส (สามเหลี่ยม/เวดจ์ สีเหลือง มีรูกลม ๆ)"""
    from matplotlib.patches import Wedge, Circle

    s = size
    ax.add_patch(Wedge((x, y), r=0.42 * s, theta1=20, theta2=160,
                        facecolor="#f4c542", edgecolor="black", lw=0.8, zorder=5))
    # รูชีส
    ax.add_patch(Circle((x - 0.06 * s, y + 0.06 * s), radius=0.045 * s,
                         facecolor="white", edgecolor="black", lw=0.4, zorder=6))
    ax.add_patch(Circle((x + 0.12 * s, y + 0.1 * s), radius=0.035 * s,
                         facecolor="white", edgecolor="black", lw=0.4, zorder=6))
    ax.add_patch(Circle((x + 0.02 * s, y - 0.06 * s), radius=0.03 * s,
                         facecolor="white", edgecolor="black", lw=0.4, zorder=6))


# ---------------------------------------------------------------------------
def draw_maze(maze, path=None, filename="maze.png", show=True):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("[!] ไม่พบ matplotlib -> ข้ามการวาดรูป (pip install matplotlib)")
        return

    fig, ax = plt.subplots(figsize=(9, 9))
    ax.set_aspect("equal")
    ax.axis("off")

    rows, cols = maze.rows, maze.cols

    # วาดกำแพง (ใช้พิกัดแบบ y ชี้ลง: แถว 0 อยู่บนสุด)
    def line(x1, y1, x2, y2):
        ax.plot([x1, x2], [rows - y1, rows - y2], color="black", lw=1.4)

    for r in range(rows):
        for c in range(cols):
            if N not in maze.open[r][c]:
                line(c, r, c + 1, r)
            if S not in maze.open[r][c]:
                line(c, r + 1, c + 1, r + 1)
            if W not in maze.open[r][c]:
                line(c, r, c, r + 1)
            if E not in maze.open[r][c]:
                line(c + 1, r, c + 1, r + 1)

    # ระบายเส้นทางเฉลย (ถ้าส่งมา)
    if path:
        xs = [c + 0.5 for (r, c) in path]
        ys = [rows - (r + 0.5) for (r, c) in path]
        ax.plot(xs, ys, color="#4aa3ff", lw=2.2, alpha=0.8, zorder=2)

    # จุดเข้า (หนูเริ่ม) และจุดออก (ชีส)  -- วาดเป็นรูปทรง ไม่พึ่งฟอนต์ emoji
    sr, sc = maze.start
    er, ec = maze.exit
    draw_mouse_icon(ax, sc + 0.5, rows - (sr + 0.5), size=0.8)
    draw_cheese_icon(ax, ec + 0.5, rows - (er + 0.5), size=0.8)

    # legend มือ ๆ (ไม่ผูกกับ label ของ patch จริง)
    from matplotlib.patches import Patch
    legend_items = [
        Patch(facecolor="#b5651d", edgecolor="none", label="START (mouse)"),
        Patch(facecolor="#f4c542", edgecolor="none", label="EXIT (cheese)"),
    ]

    ax.set_title(f"Maze {cols}x{rows}  (cell = {CELL_CM} cm)")
    ax.legend(handles=legend_items, loc="upper center",
              bbox_to_anchor=(0.5, -0.02), ncol=2)
    fig.tight_layout()
    fig.savefig(filename, dpi=130)
    print(f"[OK] บันทึกภาพเขาวงกตไว้ที่: {filename}")
    if show:
        plt.show()


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # seed ตายตัว -> รันกี่ครั้งก็ได้เขาวงกตและเส้นทางเฉลยเหมือนเดิมทุกครั้ง
    # (เปลี่ยนเลข 42 เป็นค่าอื่น ถ้าอยากได้เขาวงกตแบบใหม่แบบตายตัวชุดอื่น)
    maze, path = generate_maze(min_decisions=5, seed=42)

    print(f"ขนาดเขาวงกต : {maze.cols} x {maze.rows} ช่อง  (ช่องละ {CELL_CM} cm)")
    print(f"จุดเข้า START : {maze.start}")
    print(f"จุดออก EXIT  : {maze.exit}")
    print(f"เดินถึงกันได้ : {'ได้' if path else 'ไม่ได้'}")
    print(f"ความยาวทางสั้นสุด : {len(path)} ช่อง")
    print(f"จุดตัดสินใจบนเส้นทาง (computation) : {maze.decision_points(path)} ครั้ง")

    print()
    print(maze.to_ascii())

    # วาดรูปเป็นไฟล์ภาพ (เปลี่ยน show=True ถ้าอยากให้เด้งหน้าต่างขึ้นมา)
    draw_maze(maze, path=path, filename="maze.png", show=False)
