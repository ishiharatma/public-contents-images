import cairosvg, os
OUT=__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
F="font-family=\"'Noto Sans CJK JP','Noto Sans JP',sans-serif\""
def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def t(x,y,s,size=15,fill="#222",anchor="start",bold=False):
    fw = 'font-weight="700"' if bold else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {fw} {F}>{esc(s)}</text>'
def box(x,y,w,h,fill,stroke,rx=8,sw=1.5,dash=False):
    d=' stroke-dasharray="6,4"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
def arrow(x1,y1,x2,y2,color,dash=False,w=2.5):
    d=' stroke-dasharray="7,5"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}" marker-end="url(#a{color[1:]})"{d}/>'
def markers(colors):
    return "<defs>"+"".join(f'<marker id="a{c[1:]}" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for c in colors)+"</defs>"
G="#2e7d32"; R="#c62828"; B="#1565c0"; GR="#757575"; O="#ef6c00"
def save(name, w, h, body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="#ffffff"/>{markers([G,R,B,GR,O])}{body}</svg>'
    open(f"{OUT}/src/{name}.svg","w").write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=f"{OUT}/{name}.png", output_width=w*2)

# ---------- 図1: ステートレス ----------
W,H=1200,700
b=[t(40,48,"パケットフィルタはステートレス: 入ってくるパケットを 1 つずつルールで判定する",22,bold=True),
   t(40,78,"「応答だから通す」という判定はない。サーバー発の通信の応答も、宛先ポートで許可しておく必要がある",15,"#555")]
PFX=500; PFW=220; SRVX=900
b.append(box(PFX,100,PFW,560,"#f3e5f5","#8e24aa",rx=10))
b.append(t(PFX+PFW/2,128,"パケットフィルタ",16,"#6a1b9a","middle",True))
b.append(t(PFX+PFW/2,148,"(受信方向だけ判定)",13,"#6a1b9a","middle"))
b.append(box(SRVX,100,260,560,"#fff3e0","#ef6c00",rx=10))
b.append(t(SRVX+130,128,"サーバー(共有セグメント)",16,"#e65100","middle",True))
rows=[
 ("① 利用者が Web を見る", 190, [
   ("in","利用者","宛先ポート 80","allow tcp 80",True,"nginx が応答"),
   ("out","","応答(送信方向)","判定しない",None,"")]),
 ("② サーバーが apt で更新を取りに行く", 360, [
   ("out","パッケージ配布元","要求(送信方向)","判定しない",None,"apt が要求"),
   ("in","","応答: 宛先ポート 32768〜60999","allow tcp 32768-61000",True,"OS が選んだ一時ポート")]),
 ("③ 外から勝手に来るパケット", 530, [
   ("in","第三者","宛先ポート 40000","allow tcp 32768-61000",True,"待ち受けていなければ RST"),
   ("in","","宛先ポート 3306","deny all",False,"届かない(タイムアウト)")]),
]
for title,y0,items in rows:
    b.append(t(40,y0,title,16,"#222",bold=True))
    for i,(d,actor,label,rule,ok,srvnote) in enumerate(items):
        y=y0+32+i*58
        if actor:
            b.append(box(40,y-22,150,40,"#eceff1","#90a4ae",rx=6))
            b.append(t(115,y+3,actor,14,"#37474f","middle"))
        if d=="in":
            col = G if ok else R
            end = SRVX-8 if ok else PFX+PFW/2-14
            b.append(arrow(200,y,end,y,col))
            b.append(t(330,y-8,label,13.5,"#222","middle"))
            b.append(box(PFX+10,y+6,PFW-20,24,"#ffffff",col,rx=4,sw=1.2))
            b.append(t(PFX+PFW/2,y+23,("✓ " if ok else "× ")+rule,12.5,col,"middle",True))
        else:
            b.append(arrow(SRVX-8,y,200,y,GR,dash=True))
            b.append(t(330,y-8,label,13.5,"#555","middle"))
            b.append(t(PFX+PFW/2,y+23,rule,12.5,"#777","middle"))
        if srvnote:
            b.append(t(SRVX+20,y+5,srvnote,13.5,"#333"))
b.append(box(SRVX+12,600,236,48,"#ffebee",R,rx=6,sw=1.2))
b.append(t(SRVX+130,620,"戻り通信用のポート帯は",13,R,"middle",True))
b.append(t(SRVX+130,639,"外からも届く → 待ち受けを置かない",13,R,"middle",True))
b.append(t(40,688,"32768〜60999 は Linux の既定の一時ポート(ip_local_port_range)。サンプルは余裕を見て 32768-61000 を許可している",12.5,"#666"))
save("shared-segment-stateless-filter",W,H,"".join(b))

# ---------- 図2: ルールの評価順 ----------
W,H=1300,560
b=[t(40,48,"ルールは上から順に評価され、最初に一致したルールで決まる",22,bold=True),
   t(40,78,"どのルールにも一致しないパケットは許可(Allow)される。だから最後に「deny all」を置く",15,"#555")]
rules=[("1","tcp","198.51.100.10","22","allow","管理元からの SSH"),
       ("2","tcp","(any)","80","allow","HTTP"),
       ("3","tcp","(any)","443","allow","HTTPS"),
       ("4","fragment","(any)","-","allow","分割されたパケット"),
       ("5","icmp","(any)","-","allow","ping・経路 MTU 探索"),
       ("6","tcp","(any)","32768-61000","allow","戻り通信"),
       ("7","udp","(any)","32768-61000","allow","戻り通信(DNS など)"),
       ("8","ip","(any)","-","deny","ここまでに一致しなければ全部捨てる")]
X0=40; cols=[40,90,110,160,110,240]; Y0=110; RH=46
hdr=["#","proto","送信元","宛先ポート","動作","用途"]
x=X0
for w,hd in zip(cols,hdr):
    b.append(box(x,Y0,w,36,"#eef2f7","#b0bec5",rx=0,sw=1)); b.append(t(x+w/2,Y0+24,hd,14,"#263238","middle",True)); x+=w
for i,r in enumerate(rules):
    y=Y0+36+i*RH; x=X0
    fill = "#ffebee" if r[4]=="deny" else "#ffffff"
    for j,(w,v) in enumerate(zip(cols,r)):
        b.append(box(x,y,w,RH,fill,"#cfd8dc",rx=0,sw=1))
        col = (G if v=="allow" else R) if j==4 else "#222"
        b.append(t(x+(10 if j==5 else w/2),y+29,v,13 if j!=5 else 13,col,"start" if j==5 else "middle",j==4)); x+=w
TX=X0+sum(cols)
pk=[("管理元 198.51.100.10 → 22",1,G,"✓ 1 で許可"),
    ("どこからでも → 443",3,G,"✓ 3 で許可"),
    ("別の IP 192.0.2.7 → 22",8,R,"× 1 に一致せず、8 で破棄"),
    ("どこからでも → 3306",8,R,"× 8 で破棄")]
for k,(lab,ri,col,res) in enumerate(pk):
    py=Y0+60+k*95
    b.append(box(TX+90,py-24,300,62,"#fafafa",col,rx=8,sw=1.6))
    b.append(t(TX+240,py,lab,14,"#222","middle",True))
    b.append(t(TX+240,py+24,res,13.5,col,"middle",True))
    ry=Y0+36+(ri-1)*RH+RH/2
    b.append(arrow(TX+86,py+7,TX+8,ry,col,w=2))
b.append(t(TX+90,Y0+36+8*RH+6,"届くパケット(例)",13,"#666"))
save("shared-segment-rule-order",W,H,"".join(b))
print("ok")
