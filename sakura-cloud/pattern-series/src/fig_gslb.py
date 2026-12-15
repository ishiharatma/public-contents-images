# 2-5(DNS + GSLB で切り替える DR)の説明図
from figlib import t, box, line, save, G, R, B, GR, O

# ---------- 図1: 切り替えにかかった時間 ----------
W, H = 1200, 560
b = [t(40, 48, "切り替えにかかった時間: 障害の起き方で変わる", 22, bold=True),
     t(40, 78, "2026-12-15 に実機で各 1 回計測。ヘルスチェック 10 秒間隔。利用者 = 公開リゾルバー(8.8.8.8)経由の応答が変わりきるまで", 15, "#555")]
rows = [
    ("本番系の nginx を停止", "接続がすぐ拒否される", 13, 15, R),
    ("本番系の電源を切る", "応答がなく、タイムアウトを待つ", 32, 36, R),
    ("nginx を再開(自動で切り戻り)", "2 回続けて成功すると戻る", 46, 52, G),
    ("電源を入れる(自動で切り戻り)", "OS の起動時間を含む", 80, 88, G),
    ("force_standby を適用", "適用の完了から数える", 30, 37, B),
]
x0, sc, y0 = 360, 8, 120
for s in range(0, 101, 20):
    x = x0 + s * sc
    b.append(line(x, y0 - 8, x, y0 + 5 * 74, "#e0e0e0", 1)); b.append(t(x, y0 + 5 * 74 + 22, f"{s} 秒", 14, "#555", "middle"))
for i, (k, n, a, u, c) in enumerate(rows):
    y = y0 + i * 74
    b.append(t(40, y + 24, k, 16.5, "#222", bold=True)); b.append(t(40, y + 46, n, 14, "#555"))
    b.append(box(x0, y + 4, a * sc, 46, c, c, rx=3, sw=0))
    b.append(box(x0 + a * sc, y + 4, (u - a) * sc, 46, "#ffffff", c, rx=3, sw=2))
    b.append(t(x0 + 12, y + 33, f"GSLB {a} 秒", 15.5, "#ffffff", bold=True))
    b.append(t(x0 + u * sc + 12, y + 33, f"利用者 {u} 秒", 15.5, c, bold=True))
b.append(t(40, 540, "塗りつぶし = GSLB の応答が変わるまで。白抜き = リゾルバーのキャッシュ(TTL 10 秒)が切れるまで", 15, "#333"))
save("gslb-failover-time", W, H, "".join(b))

# ---------- 図2: GSLB が返す IP アドレス ----------
W, H = 1200, 500
b = [t(40, 48, "GSLB が返す IP アドレス: 待機系をソーリーサーバーにした場合と、両方を実サーバーにした場合", 22, bold=True),
     t(40, 78, "○ = 動いている / × = 落ちている。「推定」「未確認」以外は 2026-12-15 に実機で確認", 15, "#555")]
heads = ["本番系", "待機系", "active-standby(待機系 = ソーリーサーバー)", "active-active(両方が実サーバー)"]
xs = [40, 150, 260, 720]; ws = [104, 104, 454, 440]
for x, w, h in zip(xs, ws, heads):
    b.append(box(x, 105, w, 46, "#eceff1", "#90a4ae", rx=4)); b.append(t(x + w / 2, 134, h, 16, "#222", "middle", True))
rows = [
    ("○", "○", ("本番系だけ", G), ("両方(2 件)", G)),
    ("×", "○", ("待機系だけ", G), ("待機系だけ", G)),
    ("×", "×", ("待機系を返し続ける → つながらない", R), ("両方(マニュアルの記載。実機では未確認)", GR)),
    ("○", "×", ("本番系だけ。待機系の故障に気づけない(推定)", O), ("本番系だけ(推定)", GR)),
]
for i, (p, s, a, c) in enumerate(rows):
    y = 157 + i * 64
    for x, v in ((40, p), (150, s)):
        col = G if v == "○" else R
        b.append(box(x, y, 104, 58, "#fafafa", "#cfd8dc", rx=4)); b.append(t(x + 52, y + 39, v, 26, col, "middle", True))
    for x, w, (v, col) in ((260, 454, a), (720, 440, c)):
        b.append(box(x, y, w, 58, "#ffffff", col, rx=4, sw=2)); b.append(t(x + 16, y + 36, v, 16, "#333", bold=True))
b.append(t(40, 450, "ソーリーサーバーはヘルスチェックの対象にならない。待機系は、シンプル監視などで別に見張る", 16, "#333", bold=True))
save("gslb-answers", W, H, "".join(b))
