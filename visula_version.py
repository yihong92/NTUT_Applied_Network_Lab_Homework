import math      # [新增] 算圖上的座標
import sys

import pygame    # [新增] 畫圖

"""parameter"""
POINTS  = ['v', 'u', 't', 's', 'r']    #分支點
numbers = []    #縱軸線編號,也是參賽者號碼
labels  = []    #縱軸線末端的籤號


"""調整邊數"""
while True:
    print("請輸入邊數(3~26)")
    text = input(">>> ")
    if text.isdecimal() and 3 <= int(text) <= 26:
        sides = int(text)
        break
    print("邊數必須是 3~26 的整數,請重新輸入")
for i in range(sides):
    numbers.append(i + 1)
    labels.append(chr(ord('A') + i))


""" 建立沒有橫軸線的表:每條軸都先指向自己 """
link = {}
for point in POINTS:
    link[point] = {}
    for number in numbers:
        link[point][number] = number


def stop(n, text, reason):
    print(f"第 {n} 行錯誤:{text} → {reason}")
    sys.exit()


""" 讀檔 """
print("請輸入檔名")
filename = input(">>> ")
try:
    with open(filename, encoding="utf-8-sig") as f:
        lines = f.readlines()
except FileNotFoundError:
    print("找不到檔案:", filename)
    sys.exit()

""" 逐筆檢查並寫入 """
for n, line in enumerate(lines, 1):
    text = line.strip()
    if text == "":
        continue                                   # 空行略過

    # 1. 格式
    parts = [p.strip() for p in text.split(",")]
    if len(parts) != 3 or not (parts[0].isdecimal() and parts[1].isdecimal()):
        stop(n, text, "格式必須是 整數, 整數, 字元")
    i, j, point = int(parts[0]), int(parts[1]), parts[2]

    # 2. 範圍
    if i not in numbers or j not in numbers:
        stop(n, text, f"縱軸線必須是 1~{sides}")
    if point not in POINTS:
        stop(n, text, "分支點必須是 r, s, t, u, v")

    # 3. 相鄰
    if abs(i - j) not in (1, sides - 1):
        stop(n, text, "兩條縱軸線不相鄰")

    # 重複的線略過
    if link[point][i] == j:
        continue

    # 4. 衝突
    if link[point][i] != i or link[point][j] != j:
        stop(n, text, "分支點已經接了其他橫軸線")

    # 寫入(雙向)
    link[point][i] = j
    link[point][j] = i


""" 走訪 """
steps = {}                             # [新增] 每位參賽者的走法,給動畫照著播
for start in numbers:                  # 每位參賽者輪流出發
    axis = start                       # 一開始站在自己的縱軸線
    steps[start] = []                  # [新增]
    for point in POINTS:               # 由外到內經過 v, u, t, s, r
        before = axis                  # [新增] 換軸之前在哪一條
        axis = link[point][axis]       # 查表,換到會通往的軸
        steps[start].append((point, before, axis))    # [新增]
    print(f"No. {start} 參賽者之籤碼為[ {labels[axis - 1]} ]")
print("------------- End --------------")


# ==================== 以下是可視化,全部是新增的 ====================

""" 畫面設定 """
WIDTH, HEIGHT = 1100, 700
CENTER = (350, 350)        # 八卦圖的中心
RADIUS = 290               # 縱軸線的長度
SPEED  = 5                 # 每一格畫面走幾個像素,數字越大越快
PAUSE  = 45                # 走完一位之後停幾格畫面,再換下一位

WHITE  = (255, 255, 255)
BLACK  = (0, 0, 0)
GRAY   = (205, 205, 205)
BLUE   = (0, 0, 255)
RED    = (255, 0, 0)
GREEN  = (0, 128, 0)
YELLOW = (255, 230, 0)
ORANGE = (255, 120, 0)

# 籤號圓圈離中心多遠:邊數越多要離得越遠,才不會疊在一起
LABEL_RADIUS = max(50, sides * 26 / (2 * math.pi))

# 每個分支點離中心多遠:v 在最外圈,r 在最內圈
point_radius = {}
gap = (255 - (LABEL_RADIUS + 40)) / (len(POINTS) - 1)
for k, point in enumerate(POINTS):
    point_radius[point] = 255 - k * gap


def position(radius, axis):
    """ 第 axis 條縱軸線上,離中心 radius 的座標(1 號在右邊,逆時針排列) """
    angle = 2 * math.pi * (axis - 1) / sides
    return CENTER[0] + radius * math.cos(angle), CENTER[1] - radius * math.sin(angle)


def make_path(start):
    """ 把 steps 裡的走法換成座標:起點 → 每個分支點的換軸前、換軸後 → 籤號 """
    path = [position(RADIUS, start)]
    for point, before, after in steps[start]:
        path.append(position(point_radius[point], before))
        path.append(position(point_radius[point], after))
    path.append(position(LABEL_RADIUS, steps[start][-1][2]))
    return path


pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("八卦鬼腳圖抽籤盤")
clock = pygame.time.Clock()


def make_fonts(size):
    """ 中文用標楷體,英文和數字用 Times New Roman """
    chinese = pygame.font.SysFont(["標楷體", "dfkaisb", "microsoftjhenghei"], size)
    english = pygame.font.SysFont("timesnewroman", size)
    return chinese, english


SMALL  = make_fonts(20)
MIDDLE = make_fonts(24)
LARGE  = make_fonts(32)


def draw_text(text, fonts, color, pos, center=False):
    """ 一段一段畫,讓中文和英文各用自己的字型 """
    pieces = []
    for ch in text:
        font = fonts[1] if ch.isascii() else fonts[0]
        if pieces and pieces[-1][0] is font:
            pieces[-1][1] += ch
        else:
            pieces.append([font, ch])
    images = [font.render(piece, True, color) for font, piece in pieces]
    x, y = pos
    if center:
        x -= sum(image.get_width() for image in images) / 2
    for image in images:
        top = y - image.get_height() / 2       # y 是這行字的中線
        screen.blit(image, (x, top))
        x += image.get_width()


def draw_board():
    """ 八卦圖:底圖、縱軸線、橫軸線、分支點、號碼 """
    pygame.draw.polygon(screen, GRAY, [position(RADIUS, number) for number in numbers])
    for point in POINTS:                       # 同一層分支點的輔助線
        ring = [position(point_radius[point], number) for number in numbers]
        pygame.draw.polygon(screen, WHITE, ring, 1)
    for number in numbers:                     # 縱軸線
        pygame.draw.line(screen, BLUE, position(LABEL_RADIUS, number), position(RADIUS, number), 3)
    for point in POINTS:                       # 橫軸線:直接從 link 表讀出來
        for number in numbers:
            other = link[point][number]
            if other > number:                 # 雙向都有記錄,畫一次就好
                pygame.draw.line(screen, RED, position(point_radius[point], number),
                                 position(point_radius[point], other), 3)


def draw_marks(final):
    """ 分支點、參賽者號碼、籤號;final 是抵達的縱軸線,要標成黃色 """
    for point in POINTS:
        for number in numbers:
            pygame.draw.circle(screen, BLUE, position(point_radius[point], number), 4)
        # 分支點名稱寫在 1 號和 2 號之間
        middle = point_radius[point] * math.cos(math.pi / sides) + 15
        draw_text(point, SMALL, BLACK, position(middle, 1.5), center=True)
    for number in numbers:
        x, y = position(RADIUS + 20, number)
        pygame.draw.rect(screen, GREEN, (x - 15, y - 15, 30, 30))
        draw_text(str(number), SMALL, WHITE, (x, y), center=True)
        x, y = position(LABEL_RADIUS, number)
        pygame.draw.circle(screen, YELLOW if number == final else WHITE, (x, y), 13)
        pygame.draw.circle(screen, BLUE, (x, y), 13, 1)
        draw_text(labels[number - 1], SMALL, BLUE, (x, y), center=True)


def draw_panel():
    """ 右邊的說明:目前走到哪、查了哪一格、已經抽出的結果 """
    left = 700
    if current is None:
        draw_text("八卦鬼腳圖抽籤盤", LARGE, BLACK, (left, 50))
        draw_text("請點選外圈的號碼開始", MIDDLE, BLACK, (left, 105))
    else:
        draw_text(f"{current} 號參賽者", LARGE, BLACK, (left, 50))
        draw_text("分支點", MIDDLE, BLUE, (left, 105))
        draw_text("查表", MIDDLE, BLUE, (left + 120, 105))
        draw_text("到達縱軸線", MIDDLE, BLUE, (left + 250, 105))
        for k, (point, before, after) in enumerate(steps[current]):
            if index < 2 * k + 1:              # 還沒走到這個分支點
                break
            y = 145 + 36 * k
            draw_text(point, MIDDLE, BLACK, (left + 30, y))
            draw_text(f"link['{point}'][{before}]", MIDDLE, BLACK, (left + 105, y))
            draw_text(str(after), MIDDLE, RED if after != before else BLACK, (left + 300, y))
        if finished:
            draw_text(f"籤碼為 {results[current]}", LARGE, RED, (left, 345))

    draw_text("抽籤結果", MIDDLE, BLUE, (left, 405))
    for k, number in enumerate(sorted(results)):
        x = left + 95 * (k // 8)               # 一欄 8 個
        y = 440 + 27 * (k % 8)
        draw_text(f"No.{number} {results[number]}", SMALL, BLACK, (x, y))
    draw_text("點號碼:走一位  空白鍵:全部依序走  Esc:離開", SMALL, BLACK, (left - 20, 670))


""" 動畫的狀態 """
queue    = []       # 等著要走的參賽者
current  = None     # 正在走的參賽者
path     = []       # 這位參賽者的座標
index    = 0        # 已經走過幾段
now      = None     # 現在的位置
finished = False    # 這位是不是走完了
wait     = 0        # 走完之後還要停多久
results  = {}       # 已經走完的人和籤碼

running = True
while running:
    """ 1. 處理滑鼠和鍵盤 """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_SPACE:  # 全部重新依序走一次
                queue = list(numbers)
                results = {}
                current = None
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for number in numbers:
                if math.dist(event.pos, position(RADIUS + 20, number)) <= 22:
                    queue = [number]
                    current = None

    """ 2. 換下一位參賽者 """
    if queue and (current is None or (finished and wait == 0)):
        current = queue.pop(0)
        path = make_path(current)
        index = 0
        now = path[0]
        finished = False

    """ 3. 往前走 SPEED 個像素 """
    if current is not None and not finished:
        move = SPEED
        while move > 0 and index < len(path) - 1:
            target = path[index + 1]
            distance = math.dist(now, target)
            if distance <= move:               # 這一段走完,接著走下一段
                now = target
                index += 1
                move -= distance
            else:
                now = (now[0] + (target[0] - now[0]) * move / distance,
                       now[1] + (target[1] - now[1]) * move / distance)
                move = 0
        if index == len(path) - 1:             # 走到籤號了
            finished = True
            wait = PAUSE
            results[current] = labels[steps[current][-1][2] - 1]
    elif wait > 0:
        wait -= 1

    """ 4. 重畫畫面 """
    screen.fill(WHITE)
    draw_board()
    if current is not None:
        walked = path[:index + 1] + [now]
        pygame.draw.lines(screen, BLACK, False, walked, 7)
        for spot in walked:                    # 補圓轉角
            pygame.draw.circle(screen, BLACK, spot, 3)
    draw_marks(steps[current][-1][2] if finished else None)
    if current is not None and not finished:
        pygame.draw.circle(screen, ORANGE, now, 9)
    draw_panel()
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
