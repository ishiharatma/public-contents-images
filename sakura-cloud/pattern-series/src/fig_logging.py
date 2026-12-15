# 3-2(ログ設計)の説明図
from figlib import t, box, save, G, R, B, GR, O

W, H = 1200, 620
b = [t(40, 48, "起きたことは、どのログに残ったか", 22, bold=True),
     t(40, 78, "2026-12-15 に実機で確認。数字は、ログ計測ルールで数えた増えた行数", 15, "#555")]
heads = ["起こしたこと", "ELB のアクセスログ", "サーバーのログ(nginx / 認証)"]
xs = [40, 480, 830]; ws = [430, 340, 330]
for x, w, h in zip(xs, ws, heads):
    b.append(box(x, 105, w, 46, "#eceff1", "#90a4ae", rx=4)); b.append(t(x + w / 2, 134, h, 16, "#222", "middle", True))
rows = [
    (("ELB 経由で 21 回アクセス", "うち 1 回は 404"), ("21 件", G), ("21 件", G)),
    (("nginx を 2 台とも止めて 10 回アクセス", "利用者には 503 が返る"), ("10 件(すべて 5xx)", G), ("残らない", R)),
    (("存在しないユーザーで SSH を 3 回", "ELB を通らない"), ("残らない", R), ("3 件", G)),
    (("エージェントを止めて 10 回アクセス", "約 2 分半後に再開"), ("10 件", G), ("再開後に 10 件(欠けなし)", G)),
    (("URL に ?token=… を付けて 7 回アクセス", "クエリ文字列の値が残るか"), ("7 件に値が残った", O), ("値は残らない(nginx で除外)", B)),
]
for i, ((k, n), e, s) in enumerate(rows):
    y = 159 + i * 80
    b.append(box(40, y, 430, 72, "#fafafa", "#cfd8dc", rx=4)); b.append(t(56, y + 31, k, 16, "#222", bold=True)); b.append(t(56, y + 55, n, 14, "#555"))
    for x, w, (v, c) in ((480, 340, e), (830, 330, s)):
        b.append(box(x, y, w, 72, "#ffffff", c, rx=4, sw=2)); b.append(t(x + w / 2, y + 43, v, 17, c, "middle", True))
b.append(t(40, 592, "片方だけでは見えない障害がある。両方を同じログストレージに入れて、1 つの画面で調べる", 16, "#333", bold=True))
save("logging-which-log", W, H, "".join(b))
