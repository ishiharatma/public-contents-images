# 3-1(monitoring-baseline)の説明図と検証結果の図
import os, shutil, cairosvg
from figlib import t, box, arrow, save, esc, G, R, B, GR, O, OUT

line = lambda x1, y1, x2, y2, c, w=2, dash=False: (
    f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"'
    + (' stroke-dasharray="6,4"' if dash else "") + "/>")
P = "#6a1b9a"

# ---------- 図1: 通知は 2 系統になる ----------
W, H = 1200, 560
b = [t(40, 48, "通知は 2 系統になる: 外形監視と内部監視でメールの宛先が違う", 22, bold=True),
     t(40, 78, "シンプル監視のメールの宛先は会員の連絡先に固定。シンプル通知の通知元は、いまはモニタリングスイートだけ(2026-12-10)", 15, "#555")]
# サーバー
b += [box(40, 200, 220, 150, "#fff3e0", O, rx=10), t(150, 232, "Web サーバー", 17, "#e65100", "middle", True),
      t(150, 262, "nginx", 14, "#555", "middle"), t(150, 286, "sacloud-otel-collector", 14, "#555", "middle")]
# 系統 1: 外形
Y1 = 130
b += [box(380, Y1 - 35, 220, 70, "#e3f2fd", B, rx=10), t(490, Y1 - 5, "シンプル監視", 17, B, "middle", True),
      t(490, Y1 + 20, "HTTP / ping(外から)", 13, "#555", "middle")]
b.append(arrow(380, Y1 + 10, 262, 215, B))
b.append(t(300, 150, "確認", 13, B, "middle"))
b += [box(700, Y1 - 35, 220, 70, "#f5f5f5", GR, rx=10), t(810, Y1 - 5, "組み込みのメール通知", 16, "#333", "middle", True),
      t(810, Y1 + 20, "宛先は選べない", 13, R, "middle")]
b.append(arrow(600, Y1, 698, Y1, GR))
b += [box(1000, Y1 - 35, 170, 70, "#fafafa", GR, rx=10), t(1085, Y1 - 5, "会員の連絡先", 16, "#333", "middle", True),
      t(1085, Y1 + 20, "(緊急連絡先)", 13, "#555", "middle")]
b.append(arrow(920, Y1, 998, Y1, GR))
b.append(t(1085, Y1 + 60, "外形監視の通知", 14, B, "middle", True))
# 系統 2: 内部
Y2 = 420
b += [box(380, Y2 - 45, 220, 90, "#f3e5f5", P, rx=10), t(490, Y2 - 15, "モニタリングスイート", 17, P, "middle", True),
      t(490, Y2 + 10, "メトリクス・ログ", 13, "#555", "middle"), t(490, Y2 + 30, "アラートルール(PromQL)", 13, "#555", "middle")]
b.append(arrow(262, 330, 378, Y2 - 10, P))
b.append(t(300, 400, "送信", 13, P, "middle"))
b += [box(700, Y2 - 35, 220, 70, "#e8f5e9", G, rx=10), t(810, Y2 - 5, "シンプル通知", 17, G, "middle", True),
      t(810, Y2 + 20, "宛先を登録できる", 13, "#555", "middle")]
b.append(arrow(600, Y2, 698, Y2, G))
b += [box(1000, Y2 - 35, 170, 70, "#fafafa", G, rx=10), t(1085, Y2 - 5, "指定したメール", 16, "#333", "middle", True),
      t(1085, Y2 + 20, "(担当者など)", 13, "#555", "middle")]
b.append(arrow(920, Y2, 998, Y2, G))
b.append(t(1085, Y2 + 60, "内部監視の通知", 14, P, "middle", True))
# × の経路
b.append(line(560, Y1 + 37, 760, Y2 - 37, R, 2, True))
b.append(t(720, 250, "× シンプル監視 → シンプル通知は", 14, R, "start", True))
b.append(t(720, 272, "  つなげない", 14, R, "start", True))
b.append(t(720, 298, "宛先をそろえたいなら", 13, "#555", "start"))
b.append(t(720, 318, "Slack / Discord の Webhook", 13, "#555", "start"))
save("monitoring-two-routes", W, H, "".join(b))

# ---------- 図2: 外形監視と内部監視で気づけるもの ----------
W, H = 1200, 560
b = [t(40, 48, "外形監視と内部監視は、気づける障害が違う", 22, bold=True),
     t(40, 78, "外形は「利用者から見えているか」、内部は「中で何が起きているか」。片方だけでは見落とす", 15, "#555")]
cols = [("障害の例", 40, 520), ("シンプル監視(外形)", 560, 300), ("モニタリングスイート(内部)", 860, 300)]
y0 = 110
for name, x, w in cols:
    b.append(box(x, y0, w, 44, "#eceff1", "#90a4ae", rx=4))
    b.append(t(x + w / 2, y0 + 29, name, 16, "#263238", "middle", True))
rows = [("サーバーが落ちた・ネットワークが切れた", "○ 応答なし", "△ メトリクス途絶(absent)"),
        ("nginx が止まった", "○ HTTP が失敗", "× ホストのメトリクスは正常"),
        ("CPU が張り付いている(まだ応答はある)", "× 応答があれば OK", "○ CPU 使用率"),
        ("ディスクがもうすぐ一杯", "× 書けなくなるまで分からない", "○ ディスク使用率"),
        ("エージェントだけが止まった", "× 気づけない", "○ メトリクス途絶(absent)")]
for i, (a, s, m) in enumerate(rows):
    y = y0 + 50 + i * 72
    for x, w in [(40, 520), (560, 300), (860, 300)]:
        b.append(box(x, y, w, 66, "#ffffff", "#cfd8dc", rx=4))
    b.append(t(56, y + 41, a, 16, "#222"))
    for x, v in [(710, s), (1010, m)]:
        c = G if v.startswith("○") else (R if v.startswith("×") else O)
        b.append(t(x, y + 41, v, 15, c, "middle", True))
save("monitoring-outside-inside", W, H, "".join(b))

# ---------- 図3: 検証結果(CPU アラートと外形監視の判定) ----------
cpu = [("02:43", 0.008), ("02:44", 0.005), ("02:45", 0.254), ("02:46", 0.467), ("02:47", 0.586), ("02:48", 0.726),
       ("02:49", 0.925), ("02:50", 1.0), ("02:51", 1.0), ("02:52", 1.0), ("02:53", 1.0), ("02:54", 1.0), ("02:55", 1.0),
       ("02:56", 1.0), ("02:57", 1.0), ("02:58", 1.0), ("02:59", 1.0), ("03:00", 0.876), ("03:01", 0.677),
       ("03:02", 0.477), ("03:03", 0.278), ("03:04", 0.078), ("03:05", 0.003), ("03:06", 0.003)]
W, H = 1200, 700
b = [t(40, 48, "動作確認(2026-12-10、時刻は日本時間): CPU のアラートと外形監視の判定", 22, bold=True),
     t(40, 78, "CPU: stress-ng を 15 分。外形監視: nginx を停止して再開。値はモニタリングスイートの PromQL とシンプル監視のログから", 15, "#555")]
X0, X1, Y0, Y1 = 110, 1150, 120, 400
n = len(cpu)
xs = lambda i: X0 + (X1 - X0) * i / (n - 1)
ys = lambda v: Y1 - (Y1 - Y0) * v
b.append(box(X0, Y0, X1 - X0, Y1 - Y0, "#ffffff", "#cfd8dc", rx=0, sw=1))
for v in (0, 0.5, 1.0):
    b.append(line(X0, ys(v), X1, ys(v), "#eceff1", 1))
    b.append(t(X0 - 10, ys(v) + 5, f"{v:.1f}", 13, "#555", "end"))
b.append(t(X0 - 70, Y0 - 10, "CPU 使用率", 14, "#333"))
# 0.8 以上の区間(02:49〜02:59)と 300 秒後
i49, i54, i60 = 6, 11, 17
b.append(f'<rect x="{xs(i49)}" y="{Y0}" width="{xs(i54) - xs(i49)}" height="{Y1 - Y0}" fill="#fff3e0"/>')
b.append(line(X0, ys(0.8), X1, ys(0.8), R, 2, True))
b.append(t(X1 - 6, ys(0.8) - 8, "しきい値 0.8", 13, R, "end", True))
b.append(t((xs(i49) + xs(i54)) / 2, Y0 + 22, "0.8 以上が 300 秒", 13, O, "middle", True))
b.append(line(xs(i54), Y0, xs(i54), Y1, R, 2))
b.append(t(xs(i54) + 8, ys(0.66), "→ 300 秒続いて発報", 14, R, "start", True))
b.append(t(xs(i54) + 8, ys(0.66) + 22, "シンプル通知でメールが届いた", 14, R, "start", True))
pts = " ".join(f"{xs(i)},{ys(v)}" for i, (_, v) in enumerate(cpu))
b.append(f'<polyline points="{pts}" fill="none" stroke="{P}" stroke-width="3"/>')
for i, (lab, _) in enumerate(cpu):
    if i % 3 == 0:
        b.append(t(xs(i), Y1 + 22, lab, 13, "#555", "middle"))
# 外形監視のタイムライン
TY = 520
b.append(t(40, TY - 50, "シンプル監視(HTTP、60 秒ごと・失敗時は 10 秒ごとに再試行)", 16, "#333", bold=True))
b.append(line(X0, TY, X1, TY, "#90a4ae", 2))
ev = [("02:44:24", "nginx を停止", "#333", -2, "end"), ("02:45:02", "失敗 1 回目", O, 1, "middle"),
      ("02:45:22", "3 回連続の失敗で DOWN → 通知", R, -1, "start"),
      ("02:52:02", "nginx を再開", "#333", 1, "end"), ("02:52:22", "UP → 通知", G, -1, "start")]
tx = lambda s: X0 + (X1 - X0) * ((int(s[:2]) * 3600 + int(s[3:5]) * 60 + int(s[6:]) - (2 * 3600 + 43 * 60)) / (23 * 60))
for s, lab, c, side, anc in ev:
    x = tx(s)
    b.append(f'<circle cx="{x}" cy="{TY}" r="6" fill="{c}"/>')
    yy = {-2: TY - 18, -1: TY - 18, 1: TY + 32}[side]
    if side == -2:
        x -= 10
    b.append(t(x, yy, f"{s} {lab}", 13, c, anc, True))
b.append(f'<rect x="{tx("02:45:22")}" y="{TY + 50}" width="{tx("02:52:22") - tx("02:45:22")}" height="14" fill="#ffcdd2"/>')
b.append(t((tx("02:45:22") + tx("02:52:22")) / 2, TY + 84, "DOWN の期間(通知の宛先は会員の連絡先)", 13, R, "middle"))
b.append(t(40, 670, "メトリクスは sacloud-otel-collector 0.9.0 が 30 秒ごとに収集。CPU 使用率 = 1 − idle の rate ÷ 全 state の rate(5 分)", 13, "#777"))
save("monitoring-baseline-verification", W, H, "".join(b))
# README 用にも置く
dst = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../terraform/monitoring-baseline/docs/verification.png"))
shutil.copyfile(f"{OUT}/monitoring-baseline-verification.png", dst)
print("ok", dst)
