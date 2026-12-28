# 請求ダッシュボードの記事の構成図と説明図。python3 fig_billing.py で SVG と PNG を書き出す
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "pattern-series", "src"))
import figlib
from figlib import t, box, arrow, save, G, B, GR, O

figlib.OUT = os.path.dirname(HERE)


def poly(points, color):
    p = " ".join(f"{x},{y}" for x, y in points)
    return f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="2.5" marker-end="url(#a{color[1:]})"/>'


def part(x, y, w, h, title, notes, color, fill="#ffffff"):
    s = box(x, y, w, h, fill, color, sw=2) + t(x + w / 2, y + 32, title, 18, color, "middle", True)
    return s + "".join(t(x + w / 2, y + 58 + i * 21, n, 14, "#444", "middle") for i, n in enumerate(notes))


# --- 1. 構成図 ---
W, H = 1200, 620
b = [t(40, 46, "請求ダッシュボードの構成", 22, bold=True)]
# さくらのクラウド
b += [box(40, 80, 270, 400, "#f7fbf2", "#00B050", 12, 2), t(175, 460, "さくらのクラウド", 16, "#2e7d32", "middle", True)]
for i, (org, prj) in enumerate((("組織 A", ("プロジェクト 1", "プロジェクト 2")), ("組織 B", ("プロジェクト 3", "プロジェクト 4")))):
    y = 100 + i * 165
    b += [box(60, y, 230, 150, "#ffffff", "#90a4ae"), t(76, y + 27, org, 15, "#333", bold=True)]
    for j, n in enumerate(prj):
        b += [box(76, y + 40 + j * 50, 198, 42, "#eceff1", "#cfd8dc", 4), t(175, y + 66 + j * 50, n + " の請求 API", 13, "#333", "middle")]
# Docker Compose
b += [box(400, 80, 530, 400, "#f5f9fd", B, 12, 2), t(665, 460, "Docker Compose", 16, B, "middle", True)]
b += [part(430, 215, 200, 100, "収集", ["毎日 9 時以降に取得", "予算と比べて通知"], B),
      part(700, 215, 200, 100, "PostgreSQL", ["請求・予算・API キー", "閲覧者と見せる範囲"], B),
      part(700, 100, 200, 78, "管理画面", ["Flask"], B),
      part(700, 352, 200, 78, "Grafana", ["料金の表示"], B)]
b += [arrow(430, 265, 312, 265, B), t(355, 240, "読み取り", 13, "#333", "middle"),
      arrow(630, 265, 696, 265, B), arrow(800, 178, 800, 211, B), arrow(800, 352, 800, 319, B)]
# 人と通知
b += [part(1010, 100, 150, 78, "運営者", ["登録・設定"], G), arrow(1010, 139, 904, 139, G),
      part(1010, 352, 150, 78, "閲覧者", ["許可された範囲"], G), arrow(1010, 412, 904, 412, G),
      poly([(1085, 178), (1085, 265), (965, 265), (965, 369), (904, 369)], G)]
b += [part(430, 520, 200, 78, "Slack", ["アラートの通知先"], O), arrow(530, 315, 530, 516, O)]
save("overview", W, H, "".join(b))

# --- 2. 閲覧範囲を DB で絞る仕組み ---
W, H = 1200, 480
b = [t(40, 46, "閲覧者ごとに見える行を DB で絞る", 22, bold=True)]
xs = (40, 270, 540, 830)
for x, w, h in zip(xs, (170, 210, 230, 330), ("ログインする人", "Grafana の組織", "PostgreSQL のユーザー", "読める請求データ")):
    b.append(t(x + w / 2, 92, h, 15, "#555", "middle", True))
rows = ("サンプル商事 / コーポレートサイト", "サンプル商事 / 基幹システム", "サンプル物流 / 検証環境", "サンプル物流 / 配送追跡")
for i, (who, note, org, user, see, c) in enumerate((
        ("shoji-01", "商事担当", "shoji-01 専用", "shoji-01 専用", (0, 1), B),
        ("partner-01", "外部の協力会社", "partner-01 専用", "partner-01 専用", (0,), O))):
    y = 112 + i * 180
    m = y + 80
    b += [box(40, m - 36, 170, 72, "#ffffff", c, sw=2), t(125, m - 5, who, 16, c, "middle", True), t(125, m + 19, note, 14, "#444", "middle"),
          box(270, m - 36, 210, 72, "#ffffff", c, sw=2), t(375, m - 5, org, 16, c, "middle", True), t(375, m + 19, "接続先も専用", 14, "#444", "middle"),
          box(540, m - 36, 230, 72, "#ffffff", c, sw=2), t(655, m - 5, user, 16, c, "middle", True), t(655, m + 19, "行単位の制限(RLS)", 14, "#444", "middle"),
          arrow(210, m, 266, m, c), arrow(480, m, 536, m, c), arrow(770, m, 826, m, c), box(830, y, 330, 160, "#fafafa", "#cfd8dc", 4)]
    for j, r in enumerate(rows):
        on = j in see
        b += [box(842, y + 9 + j * 37, 306, 31, "#e8f5e9" if on else "#eeeeee", G if on else "#cfd8dc", 3), t(856, y + 30 + j * 37, r, 14, "#1b5e20" if on else "#9e9e9e", bold=on)]
save("viewer-isolation", W, H, "".join(b))
