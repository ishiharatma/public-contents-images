# 2-3(webaccel-object-storage-spa)の説明図と検証結果の図
import sys
from figlib import t, box, arrow, line, save, G, R, B, GR, O

which = sys.argv[1:] or ["scope", "cache"]

# ---------- 図1: サーバーなしで配信できる範囲 ----------
if "scope" in which:
    W, H = 1200, 760
    b = [t(40, 48, "オブジェクトストレージ + ウェブアクセラレータで、どこまで配信できるか", 22, bold=True),
         t(40, 78, "2026-12-11 に石狩第1サイトで実機確認(○ × は実機の結果。※ はマニュアルの記載)", 15, "#555")]
    rows = [
        ("HTML・JS・CSS・画像の配信", "○", "バケットは非公開のまま。直接アクセスは 403", G),
        ("HTTPS", "○", "サブドメイン型は共有 SSL。独自ドメインは Let's Encrypt を自動発行 ※", G),
        ("HTTP → HTTPS", "○", "https-redirect で 301", G),
        ("キャッシュの制御", "○", "オブジェクトの Cache-Control(s-maxage)がそのまま効く。60 秒でも可", G),
        ("キャッシュの削除", "○", "API で URL ごと・全件。すぐ反映(Terraform のリソースはない)", G),
        ("SPA のディープリンク(/app/settings)", "×", "404(XML の NoSuchKey)。index.html への振り替えはない", R),
        ("独自のエラーページ", "×", "オブジェクトストレージの XML がそのまま返る", R),
        ("圧縮(gzip / br)", "×", "CDN は圧縮しない。事前に minify して置く", O),
        ("サーバー側の処理(API・ログイン・フォーム)", "×", "AppRun やサーバーと組み合わせる(2-4)", R),
        ("バケットの暗号化", "△", "東京第1サイトだけ。石狩は 405 ※", O),
    ]
    y0 = 105
    b.append(box(40, y0, 400, 44, "#eceff1", "#90a4ae", rx=4)); b.append(t(240, y0 + 29, "やりたいこと", 17, "#263238", "middle", True))
    b.append(box(446, y0, 70, 44, "#eceff1", "#90a4ae", rx=4)); b.append(t(481, y0 + 29, "可否", 17, "#263238", "middle", True))
    b.append(box(522, y0, 638, 44, "#eceff1", "#90a4ae", rx=4)); b.append(t(841, y0 + 29, "実際の動き", 17, "#263238", "middle", True))
    for i, (a, mark, note, c) in enumerate(rows):
        y = y0 + 50 + i * 58
        b.append(box(40, y, 400, 52, "#fafafa", "#cfd8dc", rx=4)); b.append(t(56, y + 33, a, 15.5, "#222", bold=True))
        b.append(box(446, y, 70, 52, "#ffffff", "#cfd8dc", rx=4)); b.append(t(481, y + 35, mark, 22, c, "middle", True))
        b.append(box(522, y, 638, 52, "#ffffff", "#cfd8dc", rx=4)); b.append(t(538, y + 33, note, 15, "#333"))
    save("static-delivery-scope", W, H, "".join(b))

# ---------- 図2: キャッシュの動き ----------
if "cache" in which:
    W, H = 1200, 700
    b = [t(40, 48, "キャッシュの動き(実機): オブジェクトの Cache-Control が効き、キャッシュは拠点ごと", 22, bold=True),
         t(40, 78, "curl で x-cache・age・via(拠点名)を見た。2026-12-11、オリジンは石狩第1サイトのバケット", 15, "#555")]
    # ① ヘッダー
    b.append(t(40, 125, "① CDN が返す Cache-Control", 17, "#333", bold=True))
    hdr = [("index.html", "public, max-age=0, s-maxage=60", "そのまま"),
           ("assets/app.<hash>.js", "public, max-age=31536000, immutable, s-maxage=3600", "s-maxage を付け足す"),
           ("Cache-Control なし", "s-maxage=3600", "既定 TTL で付く")]
    for i, (k, v, n) in enumerate(hdr):
        y = 145 + i * 46
        b.append(box(40, y, 230, 38, "#f5f5f5", "#cfd8dc", rx=4)); b.append(t(52, y + 25, k, 14.5, "#222", bold=True))
        b.append(box(276, y, 640, 38, "#ffffff", "#cfd8dc", rx=4)); b.append(t(288, y + 25, v, 14.5, B))
        b.append(t(930, y + 25, n, 14.5, O if "足" in n else "#555", bold="足" in n))
    # ② 拠点ごと
    b.append(t(40, 320, "② 更新した直後は、拠点によって新旧が混ざる(s-maxage=3600 のファイル)", 17, "#333", bold=True))
    b.append(box(40, 340, 250, 120, "#fff3e0", O, rx=8)); b.append(t(165, 372, "オブジェクトストレージ", 16, "#333", "middle", True))
    b.append(t(165, 400, "v1 → v2 に更新", 15, "#333", "middle")); b.append(t(165, 428, "(石狩)", 14, "#777", "middle"))
    b.append(box(470, 340, 300, 56, "#e8f5e9", G, rx=8)); b.append(t(620, 375, "東京の拠点(tky02): v2", 16, G, "middle", True))
    b.append(box(470, 410, 300, 56, "#ffebee", R, rx=8)); b.append(t(620, 445, "大阪の拠点(osk04): v1(age 42)", 16, R, "middle", True))
    b.append(arrow(296, 380, 462, 368, GR)); b.append(arrow(296, 420, 462, 438, GR, dash=True))
    b.append(t(800, 372, "キャッシュがなかった拠点は新しい内容を取りに行く", 14, "#333"))
    b.append(t(800, 442, "キャッシュがある拠点は期限まで古い内容を返す", 14, "#333"))
    # ③ 対策
    b.append(t(40, 520, "③ 新しい内容を確実に届ける方法", 17, "#333", bold=True))
    opts = [("ファイル名にハッシュを付ける", "内容が変わると URL が変わる。JS・CSS・画像はこれで長く置ける", G),
            ("短い s-maxage", "index.html は 60 秒。age が 60 で 0 に戻ることを確認", B),
            ("キャッシュ削除 API", "URL 指定ですぐ OK。直後の GET は MISS で新しい内容", B)]
    for i, (k, v, c) in enumerate(opts):
        y = 540 + i * 46
        b.append(box(40, y, 300, 38, "#ffffff", c, rx=6, sw=2)); b.append(t(56, y + 25, k, 15, c, bold=True))
        b.append(t(356, y + 25, v, 15, "#333"))
    save("static-delivery-cache", W, H, "".join(b))
