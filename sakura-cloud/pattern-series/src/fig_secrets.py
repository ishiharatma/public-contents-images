# 3-4(機密情報)の説明図
from figlib import t, box, arrow, save, G, R, B, GR, O

# --- 1. 書き方によって、値がどこに残るか ---
W, H = 1200, 500
b = [t(40, 48, "書き方によって、値はどこに残るか", 22, bold=True),
     t(40, 78, "2026-12-26 に確認。保存した plan ファイルを展開して、登録した値を検索した", 15, "#555")]
heads = ["Terraform での書き方", "保存した plan ファイル", "state"]
xs = [40, 480, 830]; ws = [430, 340, 330]
for x, w, h in zip(xs, ws, heads):
    b.append(box(x, 105, w, 46, "#eceff1", "#90a4ae", rx=4)); b.append(t(x + w / 2, 134, h, 16, "#222", "middle", True))
rows = [
    (("value_wo で登録する", "write-only 属性。このサンプルの書き方"), ("残らない", G), ("残らない", G)),
    (("value で登録する", "画面の表示は (sensitive value)"), ("平文で残る", R), ("残る(スキーマから判断)", R)),
    (("データソースで読む", "復号した値が Terraform に渡る"), ("平文で残る", R), ("残る(plan 内の state で確認)", R)),
]
for i, ((k, n), p, s) in enumerate(rows):
    y = 159 + i * 80
    b.append(box(40, y, 430, 72, "#fafafa", "#cfd8dc", rx=4)); b.append(t(56, y + 31, k, 16, "#222", bold=True)); b.append(t(56, y + 55, n, 14, "#555"))
    for x, w, (v, c) in ((480, 340, p), (830, 330, s)):
        b.append(box(x, y, w, 72, "#ffffff", c, rx=4, sw=2)); b.append(t(x + w / 2, y + 43, v, 17, c, "middle", True))
b.append(t(40, 436, "画面で隠れていても、ファイルには平文で入っている", 16, "#333", bold=True))
b.append(t(40, 466, "登録は write-only で行い、読み出しは Terraform ではなくアプリの側で行う", 16, "#333"))
save("secrets-where-left", W, H, "".join(b))

# --- 2. 値を変えたとき、保管庫と plan はどうなるか ---
W, H = 1200, 560
b = [t(40, 48, "値を変えたとき、保管庫と Terraform からどう見えるか", 22, bold=True),
     t(40, 78, "2026-12-26 に実機で確認", 15, "#555")]
cols = [
    (180, "最初の apply", "版数 1 で登録", B),
    (520, "版数を 2 にして apply", "Terraform で値を変える", B),
    (860, "API で値を更新", "Terraform の外で変える", O),
]
CW = 300
for x, h, n, c in cols:
    b.append(box(x, 105, CW, 66, "#ffffff", c, sw=2))
    b.append(t(x + CW / 2, 133, h, 17, c, "middle", True)); b.append(t(x + CW / 2, 157, n, 14, "#555", "middle"))
for x in (480, 820):
    b.append(arrow(x + 4, 138, x + 36, 138, GR))
b.append(t(40, 270, "保管庫に", 16, "#222", bold=True)); b.append(t(40, 294, "ある版", 16, "#222", bold=True))
for i, (x, *_ ) in enumerate(cols):
    b.append(box(x, 195, CW, 168, "#fafafa", "#cfd8dc", rx=4))
    for v in range(1, i + 2):
        new = v == i + 1
        y = 207 + (v - 1) * 50
        b.append(box(x + 16, y, CW - 32, 42, "#e8f5e9" if new else "#ffffff", G if new else GR, rx=4, sw=2 if new else 1.5))
        b.append(t(x + CW / 2, y + 27, f"版 {v}  " + ("最新" if new else "取り出せる" if i == 1 else "以前の版"), 16, G if new else "#555", "middle", new))
b.append(t(40, 402, "plan での", 16, "#222", bold=True)); b.append(t(40, 426, "見え方", 16, "#222", bold=True))
for (x, *_), (v, c) in zip(cols, (("追加として出る", G), ("更新として出る", G), ("差分なし(変更に気づかない)", R))):
    b.append(box(x, 379, CW, 50, "#ffffff", c, rx=4, sw=2)); b.append(t(x + CW / 2, 410, v, 16, c, "middle", True))
b.append(t(40, 480, "更新しても、古い版は消えない。漏れた値は、発行元(DB や外部サービス)で無効にする", 16, "#333", bold=True))
b.append(t(40, 512, "外で変えた値は plan に出ない。更新の手順は、Terraform か API のどちらかに決める", 16, "#333", bold=True))
save("secrets-versions", W, H, "".join(b))
