import sys

"""parameter"""
POINTS  = ['v', 'u', 't', 's', 'r']    # 分支點,由外到內,順序不可更改
numbers = []    # 縱軸線編號,也是參賽者號碼
labels  = []    # 縱軸線末端的籤號 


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


for start in numbers:                  # 參賽者輪流出發
    axis = start                       # 一開始站在自己的縱軸線
    for point in POINTS:               # 由外到內經過 v, u, t, s, r
        axis = link[point][axis]       # 查表,換到會通往的軸
    print(f"No. {start} 參賽者之籤碼為[ {labels[axis - 1]} ]")
print("------------- End --------------")