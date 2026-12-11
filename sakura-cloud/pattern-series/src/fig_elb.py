# 2-1(enhanced-lb-three-tier-web)の説明図と検証結果の図
import os, shutil
from figlib import t, box, arrow, save, G, R, B, GR, O, OUT

line = lambda x1, y1, x2, y2, c, w=2, dash=False: (
    f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"'
    + (' stroke-dasharray="6,4"' if dash else "") + "/>")
P = "#6a1b9a"

# ---------- 図1: 3 つの負荷分散の比較 ----------
W, H = 1200, 700
b = [t(40, 48, "さくらのクラウドの 3 つの負荷分散: どこで振り分けるかが違う", 22, bold=True),
     t(40, 78, "料金は税込・最小構成の月額(2026-12-11 確認)。Web を 2 台にして HTTPS で公開するなら、まずエンハンスドロードバランサ", 15, "#555")]
cols = [("", 40, 230), ("ロードバランサ", 270, 300), ("エンハンスドロードバランサ", 570, 300), ("GSLB", 870, 290)]
hc = ["#eceff1", "#e3f2fd", "#e8f5e9", "#fff3e0"]
y0 = 100
for (name, x, w), c in zip(cols, hc):
    b.append(box(x, y0, w, 48, c, "#90a4ae", rx=4))
    b.append(t(x + w / 2, y0 + 31, name, 17, "#263238", "middle", True))
rows = [
    ("振り分ける場所", "ゾーン内(L4)", "ELB(L7 のプロキシ)", "DNS の応答"),
    ("方式", "DSR(応答はサーバーから直接)", "ELB が受けてサーバーへ転送", "ホスト名に複数の IP を返す"),
    ("サーバーの置き場所", "スイッチ / ルータ＋スイッチ配下", "グローバル IP を持つサーバー", "グローバル IP(他リージョン・VPS も可)"),
    ("サーバー側の設定", "ループバックに VIP、ARP の設定", "不要(オリジンガードは任意)", "不要"),
    ("HTTPS の終端", "×(TCP のみ)", "○ Let's Encrypt 連携", "×(サーバーで終端)"),
    ("切り替わる速さ", "ヘルスチェックで判定", "すぐ(実機で 1 秒以内)", "最短 30 秒 + DNS キャッシュ"),
    ("最小の月額", "2,619 円(シングル)", "385 円(地域固定・100CPS)", "550 円"),
    ("向く用途", "TCP の負荷分散、閉域", "Web の負荷分散・HTTPS", "リージョンをまたぐ DR"),
]
for i, row in enumerate(rows):
    y = y0 + 54 + i * 64
    for j, (v, (_, x, w)) in enumerate(zip(row, cols)):
        b.append(box(x, y, w, 58, "#fafafa" if j == 0 else "#ffffff", "#cfd8dc", rx=4))
        c = "#222"
        if v.startswith("○"):
            c = G
        elif v.startswith("×"):
            c = R
        b.append(t(x + w / 2, y + 36, v, 15 if j else 15, c, "middle", j == 0 or v[0] in "○×"))
# 推奨列を強調
b.append(box(570, y0, 300, 54 + len(rows) * 64, "none", G, rx=6, sw=3))
save("elb-three-ways", W, H, "".join(b))

# ---------- 図2: オリジンガード ----------
W, H = 1200, 600
b = [t(40, 48, "パケットフィルタ + オリジンガードで、ELB 経由のリクエストだけを通す", 22, bold=True),
     t(40, 78, "ELB はトークンを X-Origin-Guard ヘッダーに付けて転送する。ヘルスチェックにはヘッダーが付かないので /healthz は対象外にする", 15, "#555")]
SX = 760
b += [box(SX, 110, 400, 450, "#fff3e0", O, rx=10), t(SX + 200, 140, "Web サーバー(共有セグメント)", 17, "#e65100", "middle", True)]
b += [box(560, 110, 150, 450, "#f3e5f5", P, rx=10), t(635, 140, "パケット", 16, P, "middle", True), t(635, 162, "フィルタ", 16, P, "middle", True)]
b += [box(SX + 20, 180, 360, 60, "#ffffff", "#bdbdbd", rx=6), t(SX + 200, 205, "nginx", 16, "#333", "middle", True),
      t(SX + 200, 228, "トークンが一致しなければ 403", 13, "#555", "middle")]
cases = [
    (270, "利用者 → このサンプルの ELB", "X-Origin-Guard: 正しいトークン", B, "通す", "200(ページを返す)", G),
    (350, "ELB のヘルスチェック", "HEAD /healthz(ヘッダーなし)", O, "通す", "/healthz は対象外 → 200", G),
    (430, "別の ELB(同じプロキシ元から)", "ヘッダーなし・違うトークン", GR, "通す", "403(サーバー上で同じ条件を試した)", R),
    (510, "インターネットから直接", "Web のグローバル IP:80", R, "破棄", "届かない(タイムアウト)", R),
]
for y, who, hdr, c, pf, res, rc in cases:
    b.append(box(40, y - 34, 330, 62, "#ffffff", c, rx=8))
    b.append(t(56, y - 8, who, 15, "#222", "start", True))
    b.append(t(56, y + 16, hdr, 13, "#555"))
    if pf == "破棄":
        b.append(arrow(372, y, 600, y, c))
        b.append(t(635, y + 5, "× 破棄", 15, R, "middle", True))
    else:
        b.append(arrow(372, y, 560, y, c))
        b.append(t(635, y + 5, "○ 許可", 14, G, "middle", True))
        b.append(arrow(710, y, SX + 18, y, c))
        b.append(t(SX + 200, y + 5, res, 15, rc, "middle", True))
b.append(t(465, 590, "パケットフィルタは送信元がプロキシ元ネットワークかで、nginx はトークンで判定する", 14, "#555", "middle"))
save("elb-origin-guard", W, H, "".join(b))

# ---------- 図3: 検証結果 ----------
W, H = 1200, 640
b = [t(40, 48, "動作確認(2026-12-11、dev・東京第2ゾーン): 振り分け・切り離し・オリジンガード", 22, bold=True),
     t(40, 78, "ELB の FQDN に curl で連続アクセスし、応答したサーバーのホスト名を数えた", 15, "#555")]
# 左: 振り分け
b.append(t(40, 125, "① ELB 経由で 8 回", 17, "#333", bold=True))
for i, (n, c) in enumerate([("dev-web-1", 3), ("dev-web-2", 5)]):
    y = 150 + i * 50
    b.append(t(40, y + 26, n, 15, "#333"))
    b.append(f'<rect x="150" y="{y + 8}" width="{c * 50}" height="26" fill="{B}"/>')
    b.append(t(160 + c * 50, y + 27, f"{c} 回", 15, B, "start", True))
# 左下: 切り離し
b.append(t(40, 300, "② web-1 の nginx を止めて 6 回ずつ", 17, "#333", bold=True))
steps = [("停止の直後", 0, 6), ("再開の直後", 3, 3)]
for i, (lab, n1, n2) in enumerate(steps):
    y = 325 + i * 60
    b.append(t(40, y + 27, lab, 15, "#333"))
    x = 160
    if n1:
        b.append(f'<rect x="{x}" y="{y + 8}" width="{n1 * 50}" height="26" fill="#90caf9"/>')
        b.append(t(x + n1 * 25, y + 27, f"web-1 {n1}", 12, "#0d47a1", "middle", True))
        x += n1 * 50
    b.append(f'<rect x="{x}" y="{y + 8}" width="{n2 * 50}" height="26" fill="{B}"/>')
    b.append(t(x + n2 * 25, y + 27, f"web-2 {n2}", 12, "#fff", "middle", True))
b.append(t(40, 470, "停止中も 5xx は返らず、6 回とも 200 だった", 13, "#777"))
b.append(t(40, 492, "(ヘルスチェックの間隔 10 秒より早く切り替わった)", 13, "#777"))
# 右: チェック表
X = 600
b.append(t(X, 125, "③ そのほかの確認", 17, "#333", bold=True))
checks = [("Web のグローバル IP:80 に直接", "タイムアウト", G),
          ("Web 上でヘッダーなし / 違うトークン", "403", G),
          ("ELB からのリクエスト", "X-Origin-Guard 付き", G),
          ("ELB のヘルスチェック", "HEAD /healthz・ヘッダーなし", O),
          ("2 枚目の NIC(eth1)", "192.168.10.11 / .12 が付いた", G),
          ("Web → DB(5432 番)", "2 台とも接続できた", G),
          ("ログ・残ったスクリプトのトークン", "0 件", G)]
for i, (k, v, c) in enumerate(checks):
    y = 145 + i * 56
    b.append(box(X, y, 560, 50, "#ffffff", "#cfd8dc", rx=4))
    b.append(t(X + 14, y + 31, k, 15, "#222"))
    b.append(t(X + 546, y + 31, v, 15, c, "end", True))
b.append(t(40, 610, "apply 6 分 59 秒(DB アプライアンスが 6 分 45 秒)、destroy 1 分 11 秒。HTTPS(Let's Encrypt)は独自ドメインが要るため未確認", 13, "#777"))
save("elb-three-tier-verification", W, H, "".join(b))
dst = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "../../../../terraform/enhanced-lb-three-tier-web/docs/verification.png"))
shutil.copyfile(f"{OUT}/elb-three-tier-verification.png", dst)
print("ok", dst)
