#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_SIDES 26
#define POINT_COUNT 5

const char POINTS[POINT_COUNT] = {'v', 'u', 't', 's', 'r'};  /* 分支點,由外到內,順序不可更改 */
int  numbers[MAX_SIDES];                 /* 縱軸線編號,也是參賽者號碼 */
char labels[MAX_SIDES];                  /* 縱軸線末端的籤號 */
int  link_table[POINT_COUNT][MAX_SIDES + 1];  /* [分支點][縱軸線] = 會通到的縱軸線 */
int  sides;

/* 回傳分支點在 POINTS 中的索引,找不到回傳 -1 */
int pointIndex(char c)
{
    for (int p = 0; p < POINT_COUNT; p++) {
        if (POINTS[p] == c)
            return p;
    }
    return -1;
}

/* 顯示第幾行、內容、原因,然後結束程式 */
void stop(int n, const char *text, const char *reason)
{
    printf("第 %d 行錯誤:%s → %s\n", n, text, reason);
    exit(1);
}

/* 從鍵盤讀一行,並去掉結尾的換行 */
void readInput(char *buffer, int size)
{
    printf(">>> ");
    if (fgets(buffer, size, stdin) == NULL)
        exit(1);
    buffer[strcspn(buffer, "\r\n")] = '\0';
}

/* 輸入邊數,必須是 3~26 的整數 */
void inputSides(void)
{
    char input[50], extra;

    while (1) {
        printf("請輸入邊數(3~26)\n");
        readInput(input, sizeof(input));
        /* 剛好讀到 1 個整數,後面沒有多餘的字 */
        if (sscanf(input, "%d %c", &sides, &extra) == 1
            && sides >= 3 && sides <= MAX_SIDES)
            return;
        printf("邊數必須是 3~26 的整數,請重新輸入\n");
    }
}

/* 建立沒有橫軸線的表:每條軸都先指向自己 */
void buildTable(void)
{
    for (int i = 0; i < sides; i++) {
        numbers[i] = i + 1;
        labels[i] = 'A' + i;
    }
    for (int p = 0; p < POINT_COUNT; p++) {
        for (int i = 0; i < sides; i++)
            link_table[p][numbers[i]] = numbers[i];
    }
}

/* 逐行檢查橫軸線,合法就寫入 */
void loadFile(const char *filename)
{
    char text[200];
    int n = 0;                           /* 目前第幾行 */
    FILE *f = fopen(filename, "r");

    if (f == NULL) {
        printf("找不到檔案:%s\n", filename);
        exit(1);
    }

    while (fgets(text, sizeof(text), f) != NULL) {
        int i, j;
        char point, extra;

        n++;
        text[strcspn(text, "\r\n")] = '\0';

        /* 有些編輯器會在檔案開頭加上隱藏符號(BOM),去掉它 */
        if (n == 1 && strncmp(text, "\xEF\xBB\xBF", 3) == 0)
            memmove(text, text + 3, strlen(text + 3) + 1);

        if (sscanf(text, " %c", &extra) != 1)
            continue;                    /* 空行略過 */

        /* 1. 格式:剛好 3 個值,後面沒有多餘的字 */
        if (sscanf(text, "%d , %d , %c %c", &i, &j, &point, &extra) != 3)
            stop(n, text, "格式必須是 整數, 整數, 字元");

        /* 2. 範圍 */
        if (i < 1 || i > sides || j < 1 || j > sides)
            stop(n, text, "縱軸線編號超出範圍");
        int p = pointIndex(point);
        if (p == -1)
            stop(n, text, "分支點必須是 r, s, t, u, v");

        /* 3. 相鄰 */
        if (abs(i - j) != 1 && abs(i - j) != sides - 1)
            stop(n, text, "兩條縱軸線不相鄰");

        /* 重複的線略過 */
        if (link_table[p][i] == j)
            continue;

        /* 4. 衝突:任一端已經不是指向自己 */
        if (link_table[p][i] != i || link_table[p][j] != j)
            stop(n, text, "分支點已經接了其他橫軸線");

        /* 寫入(雙向) */
        link_table[p][i] = j;
        link_table[p][j] = i;
    }
    fclose(f);
}

/* 走訪並輸出籤碼 */
void walk(void)
{
    for (int k = 0; k < sides; k++) {
        int start = numbers[k];
        int axis = start;                /* 一開始站在自己的縱軸線 */

        for (int p = 0; p < POINT_COUNT; p++)
            axis = link_table[p][axis];  /* 查表,換到會通往的軸 */

        printf("No. %d 參賽者之籤碼為[ %c ]\n", start, labels[axis - 1]);
    }
    printf("------------- End --------------\n");
}

int main(void)
{
    char filename[260];

    inputSides();
    buildTable();

    printf("請輸入檔名\n");
    readInput(filename, sizeof(filename));
    loadFile(filename);

    walk();
    return 0;
}