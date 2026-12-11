# 2-2(database-appliance-replica)の説明図と検証結果の図
import sys
from figlib import t, box, arrow, save, G, R, B, GR, O

which = sys.argv[1:] or ["choice", "verify"]

# ---------- 図1: アプライアンスか自前か ----------
if "choice" in which:
    W, H = 1200, 780
    b = [t(40, 48, "データベースはアプライアンスか自前か: 手間を減らす代わりに、選べないことがある", 22, bold=True),
         t(40, 78, "PostgreSQL の場合(2026-12-11 確認。公式マニュアルと実機)。手間を減らしたいならまず通常構成、止められないなら冗長化オプションか自前", 15, "#555")]
    cols = [("", 40, 220), ("アプライアンス(通常)", 260, 310), ("アプライアンス(冗長化オプション)", 570, 310), ("サーバーに自前で建てる", 880, 290)]
    hc = ["#eceff1", "#e8f5e9", "#e3f2fd", "#fff3e0"]
    y0 = 100
    for (name, x, w), c in zip(cols, hc):
        b.append(box(x, y0, w, 48, c, "#90a4ae", rx=4))
        b.append(t(x + w / 2, y0 + 31, name, 17, "#263238", "middle", True))
    rows = [
        ("構築・OS の更新", "○ 不要", "○ 不要", "× 自分で行う"),
        ("PostgreSQL の版", "15 だけ(新規作成)", "15 だけ", "○ 自由に選べる"),
        ("スーパーユーザー", "× なし(拡張は一覧から)", "× なし", "○ あり"),
        ("定期バックアップ", "○ 8 世代・追加料金なし", "NFS に置く(別途用意)", "× 自分で作る"),
        ("PITR", "×(MariaDB だけ)", "×", "○ 自分で構成すれば可"),
        ("ホスト障害のとき", "自動再起動で 10〜15 分", "○ 約 30 秒で切り替え", "自分で設計する"),
        ("リードレプリカ", "○ 3 台まで(昇格不可)", "× 使えない", "○ 自分で構成"),
        ("ディスク暗号化(KMS)", "○", "× 使えない", "○"),
        ("最小の構成", "1 コア 2GB・10GB(2,750 円/月)", "4 コア 4GB・90GB から", "サーバーとディスクの料金"),
    ]
    for i, row in enumerate(rows):
        y = y0 + 54 + i * 66
        for j, (v, (_, x, w)) in enumerate(zip(row, cols)):
            b.append(box(x, y, w, 60, "#fafafa" if j == 0 else "#ffffff", "#cfd8dc", rx=4))
            c = "#222"
            if v.startswith("○"):
                c = G
            elif v.startswith("×"):
                c = R
            b.append(t(x + w / 2, y + 37, v, 15, c, "middle", j == 0 or v[0] in "○×"))
    b.append(box(260, y0, 310, 54 + len(rows) * 66, "none", G, rx=6, sw=3))
    save("db-appliance-or-self", W, H, "".join(b))

# ---------- 図2: 検証結果 ----------
if "verify" in which:
    W, H = 1200, 660
    b = [t(40, 48, "動作確認(2026-12-11、東京第2ゾーン): レプリカの遅れ・接続元の制限・設定変更とバックアップ", 22, bold=True),
         t(40, 78, "動作確認用サーバー(.21)から psql で確かめ、バックアップは API の履歴で確認した", 15, "#555")]
    # ① 遅れ
    b.append(t(40, 125, "① マスターに書いて、レプリカで読めるまで", 17, "#333", bold=True))
    bars = [("小さな INSERT(1 行)", 0.11, "0.11 秒(接続時間込み)"), ("100 万行・258 MB を投入", 2.5, "コミットから 2.5 秒")]
    for i, (lab, v, txt) in enumerate(bars):
        y = 150 + i * 56
        b.append(t(40, y + 24, lab, 15))
        b.append(box(260, y + 4, max(6, v * 75), 30, B, B, rx=3))
        b.append(t(270 + max(6, v * 75), y + 26, txt, 15, B, bold=True))
    b.append(t(40, 285, "レプリカへの INSERT → ERROR: cannot execute INSERT in a read-only transaction", 14, R))
    # ② 接続元
    b.append(t(640, 125, "② source_ranges(接続元の制限)", 17, "#333", bold=True))
    rows = [("送信元 .21(許可)", "マスター・レプリカとも接続できる", G), ("送信元 .99(許可していない)", "応答なしでタイムアウト(5 秒)", R),
            ("レプリカ .12 → マスター", "許可しないとレプリカが起動しない", O)]
    for i, (a, r, c) in enumerate(rows):
        y = 145 + i * 50
        b.append(box(640, y, 520, 42, "#ffffff", c, rx=6))
        b.append(t(656, y + 27, a, 14, "#222", bold=True))
        b.append(t(890, y + 27, r, 14, c, bold=True))
    # ③ タイムライン
    b.append(t(40, 345, "③ 設定変更(バックアップ時刻)の apply 中に、1 秒ごとに接続した結果(日本時間)", 17, "#333", bold=True))
    X0, X1 = 200, 1140
    t0, t1 = 27 * 60 + 0, 29 * 60 + 30  # 19:27:00〜19:29:30(秒)
    sx = lambda s: X0 + (s - t0) / (t1 - t0) * (X1 - X0)
    for lab, y, down in [("マスター", 380, (27 * 60 + 39, 28 * 60 + 49)), ("レプリカ", 430, None)]:
        b.append(t(40, y + 22, lab, 15, bold=True))
        b.append(box(X0, y, X1 - X0, 30, "#e8f5e9", G, rx=3))
        if down:
            b.append(box(sx(down[0]), y, sx(down[1]) - sx(down[0]), 30, "#ffcdd2", R, rx=3))
            b.append(t((sx(down[0]) + sx(down[1])) / 2, y + 21, "約 70 秒つながらない", 14, R, "middle", True))
        else:
            b.append(t((X0 + X1) / 2, y + 21, "ずっとつながる", 14, G, "middle", True))
    for s, lab in [(27 * 60 + 7, "19:27:07 apply 開始"), (28 * 60 + 47, "19:28:47 apply 完了")]:
        b.append(f'<line x1="{sx(s)}" y1="372" x2="{sx(s)}" y2="470" stroke="#555" stroke-width="1.5" stroke-dasharray="4,3"/>')
        b.append(t(sx(s), 490, lab, 13, "#555", "middle"))
    # ④ バックアップ
    b.append(t(40, 540, "④ 定期バックアップ(v1)。指定時刻の 3 秒後に SQL のダンプで取られ、8 世代まで残る", 17, "#333", bold=True))
    bk = [("18:45 指定", "18:45:03 取得", "2,494 バイト(テーブルなし)"), ("19:45 指定", "19:45:03 取得", "約 3 MB(258 MB のテーブル。実行 5 秒)")]
    for i, (a, c, d) in enumerate(bk):
        y = 560 + i * 44
        b.append(box(40, y, 1120, 36, "#ffffff", "#90a4ae", rx=6))
        b.append(t(60, y + 24, a, 15, "#222", bold=True))
        b.append(t(230, y + 24, c, 15, G, bold=True))
        b.append(t(420, y + 24, d, 15))
    save("db-replica-verification", W, H, "".join(b))
