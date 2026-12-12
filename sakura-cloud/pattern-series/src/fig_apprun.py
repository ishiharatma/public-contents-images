# 2-4(AppRun 共用型 / 専有型)の説明図と検証結果の図
import sys
from figlib import t, box, arrow, line, save, G, R, B, GR, O

which = sys.argv[1:] or ["choice", "traffic", "verify"]

# ---------- 図1: VM・共用型・専有型の比べ方 ----------
if "choice" in which:
    W, H = 1200, 700
    b = [t(40, 48, "コンテナを動かす 3 つの選択肢: 仮想サーバ・AppRun 共用型・AppRun 専有型", 22, bold=True),
         t(40, 78, "料金は税込(2026-12-11〜12 に公式の料金ページで確認)。専有型の比較はマニュアルの比較表より", 15, "#555")]
    cols = [("仮想サーバ(VM)", GR), ("AppRun 共用型", G), ("AppRun 専有型", B)]
    rows = [
        ("最小の構成", ["1 コア / 1 GB のサーバー 1 台", "0.5vCPU / 1GiB のコンテナ", "ワーカ 1vCPU / 2GB + LB"]),
        ("料金の単位", ["時間額 7 円〜(月額 1,540 円〜。ゾーンで違う)", "時間額 5 円 × 起動中の数。月額なし", "ワーカ 55 円/時〜(月額 11,000 円)+ LB"]),
        ("使わない時間", ["止めると本体は無料。ディスク代はかかる", "0 台まで縮む(課金なし)", "ワーカは動き続ける"]),
        ("スケール", ["自分で台数を足す", "同時リクエスト数で 0〜10", "CPU 使用率で。ワーカも増減"]),
        ("ネットワーク", ["スイッチ・共有セグメント", "公開 URL(HTTPS)だけ。スイッチ不可", "スイッチに接続できる"]),
        ("プロトコル", ["何でも", "HTTPS だけ", "HTTP / HTTPS / TCP"]),
        ("送信元の制限", ["パケットフィルタ", "パケットフィルタ(IPv4、10 件)", "LB とネットワークの設計で"]),
        ("OS の面倒", ["自分で更新する", "見なくてよい", "見なくてよい"]),
    ]
    x0, wl, wc = 40, 200, 312
    y0 = 105
    b.append(box(x0, y0, wl, 46, "#eceff1", "#90a4ae", rx=4))
    for i, (name, c) in enumerate(cols):
        x = x0 + wl + 6 + i * (wc + 6)
        b.append(box(x, y0, wc, 46, "#ffffff", c, rx=4, sw=2.5))
        b.append(t(x + wc / 2, y0 + 30, name, 18, c, "middle", True))
    for r, (k, vals) in enumerate(rows):
        y = y0 + 52 + r * 58
        b.append(box(x0, y, wl, 52, "#fafafa", "#cfd8dc", rx=4)); b.append(t(x0 + 14, y + 33, k, 15.5, "#222", bold=True))
        for i, v in enumerate(vals):
            x = x0 + wl + 6 + i * (wc + 6)
            b.append(box(x, y, wc, 52, "#ffffff", "#cfd8dc", rx=4)); b.append(t(x + 12, y + 33, v, 14.5, "#333"))
    b.append(t(40, 668, "目安: 小さな Web アプリ・社内ツールは共用型。スイッチの先の DB につなぐ・TCP を受ける・常に一定の負荷があるなら専有型か VM", 15, "#333", bold=True))
    save("apprun-three-choices", W, H, "".join(b))

# ---------- 図2: traffics を固定したままデプロイすると ----------
if "traffic" in which:
    W, H = 1200, 600
    b = [t(40, 48, "traffics の version_index は「新しい順の位置」。指定したままデプロイすると割合がずれる", 22, bold=True),
         t(40, 78, "2026-12-12 に実機で確認(60 回のアクセスで数えた)。traffics = [{version_index=0, percent=80}, {version_index=1, percent=20}]", 15, "#555")]

    def col(x, title, vers, note, note_c):
        out = [t(x, 130, title, 18, "#333", bold=True)]
        for i, (name, idx, pct, c) in enumerate(vers):
            y = 150 + i * 78
            out.append(box(x, y, 300, 64, "#ffffff", c, rx=8, sw=2))
            out.append(t(x + 16, y + 28, name, 17, c, bold=True))
            out.append(t(x + 16, y + 52, idx, 14, "#555"))
            out.append(t(x + 286, y + 42, pct, 22, c, "end", True))
        out.append(t(x, 420, note, 15, note_c, bold=True))
        return out

    b += col(40, "① v2 をデプロイして振り分け", [
        ("v2(00002)", "version_index = 0", "80%(48 回)", G),
        ("v1(00001)", "version_index = 1", "20%(12 回)", B),
    ], "意図どおり: 新しい v2 に 80%", G)
    b.append(arrow(360, 260, 440, 260, GR, w=3))
    b += col(460, "② 同じ traffics のまま v3 をデプロイ", [
        ("v3(00003)", "version_index = 0", "80%(45 回)", R),
        ("v2(00002)", "version_index = 1", "20%(15 回)", B),
        ("v1(00001)", "version_index = 2", "0%", GR),
    ], "試していない v3 に、いきなり 80%", R)
    b.append(box(880, 150, 280, 220, "#fff8e1", O, rx=8))
    for i, s in enumerate(["plan の差分は env だけ。", "traffics は設定値が同じなので", "差分に出ない", "", "対策: 振り分けが終わったら", "traffics を空に戻してから", "次のデプロイをする"]):
        b.append(t(896, 182 + i * 26, s, 15, "#333", bold=(i in (0, 4))))
    b.append(t(40, 470, "プロバイダはバージョン一覧 API の並び(新しい順)の位置で指定する。名前で固定する方法はない(sacloud/sakura v3.16.1)", 15, "#333"))
    b.append(t(40, 500, "traffics を指定しなければ、常に最新のバージョンに 100%(切り替え直後の数回は旧バージョンが応答した)", 15, "#333"))
    save("apprun-traffic-shift", W, H, "".join(b))

# ---------- 図3: 検証の結果 ----------
if "verify" in which:
    W, H = 1200, 640
    b = [t(40, 48, "AppRun 共用型の実機検証(apprun-shared-web、2026-12-12、sacloud/sakura v3.16.1)", 22, bold=True),
         t(40, 78, "curl でアクセスして確かめた。インスタンス ID・起動時刻・バージョン名はアプリの /api/info が返す", 15, "#555")]
    rows = [
        ("作成", "AppRun 7 秒。secret をキーの昇順に書かないと inconsistent result after apply", O),
        ("認証", "/api/health 200、未認証・誤ったパスワード 401、存在しないパス 404", G),
        ("シークレット", "アプリで受け取れた(SHA-256 一致)。state に値なし。変数の値は state に残る", G),
        ("変数を変えたときの plan", "env = (sensitive value) としか出ない。何が変わるか読めない", O),
        ("バージョン", "変更ごとに 00001 → 00002。切り替え直後の数回は旧バージョンが応答", G),
        ("振り分け 80 / 20", "60 回中 48 / 12。version_index = 0 が最新", G),
        ("送信元 IP の制限", "許可外は数秒後から 403 Forbidden(/api/health も)。許可すると 200", G),
        ("ゼロスケール", "5・10・20 分あけると別のインスタンスが起動。応答まで 3.7・6.5・3.7 秒", B),
    ]
    y0 = 105
    for i, (k, v, c) in enumerate(rows):
        y = y0 + i * 62
        b.append(box(40, y, 270, 54, "#fafafa", "#cfd8dc", rx=4)); b.append(t(56, y + 34, k, 16, "#222", bold=True))
        b.append(box(316, y, 844, 54, "#ffffff", c, rx=4, sw=2)); b.append(t(332, y + 34, v, 15.5, "#333"))
    save("apprun-verification", W, H, "".join(b))
