import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import *
# ---- 図1: 3 つのつなぎ方 ----
W,H=1260,560
b=[t(40,48,"ゾーン・ネットワークをまたぐ 3 つの手段: 何と何を、どの層でつなぐか",22,bold=True),
   t(40,78,"ブリッジは同じセグメントを延ばす(L2)。ネットワークスイートとローカルルータは別々のセグメントを経路でつなぐ(L3)",15,"#555")]
PW=380; GAP=30; Y=110
panels=[("ブリッジ接続","L2: 1 つのセグメントを延ばす",B),("ネットワークスイート","L3: 同じリージョンのサブネットをつなぐ",G),("ローカルルータ","L3: プロジェクト・会員 ID をまたぐ",P)]
for i,(ttl,sub,col) in enumerate(panels):
    x=40+i*(PW+GAP)
    b.append(box(x,Y,PW,390,"#fafafa",col,rx=10,sw=2))
    b.append(t(x+PW/2,Y+32,ttl,18,col,"middle",True)); b.append(t(x+PW/2,Y+56,sub,13.5,"#444","middle"))
def zone(x,y,w,h,label):
    return box(x,y,w,h,"#f1f8e9","#9ccc65",rx=6,sw=1.2)+t(x+w/2,y+h-8,label,12.5,"#558b2f","middle",True)
def node(x,y,label,col="#37474f",fill="#eceff1",w=110):
    return box(x-w/2,y-17,w,34,fill,col,rx=5,sw=1.3)+t(x,y+5,label,13,col,"middle")
# panel1 bridge
x=40; b+= [zone(x+20,Y+80,160,200,"東京第1ゾーン"), zone(x+200,Y+80,160,200,"石狩第2ゾーン")]
b+= [node(x+100,Y+120,"サーバー"),node(x+280,Y+120,"サーバー")]
b+= [node(x+100,Y+200,"スイッチ",B,"#e3f2fd"),node(x+280,Y+200,"スイッチ",B,"#e3f2fd")]
b+= [line(x+100,Y+137,x+100,Y+183,B),line(x+280,Y+137,x+280,Y+183,B)]
b+= [line(x+155,Y+200,x+225,Y+200,B,5)]
b.append(t(x+190,Y+300,"↑ ブリッジ(スイッチ同士を L2 で接続)",13,B,"middle",True))
b.append(t(x+PW/2,Y+365,"192.168.80.0/24 を両ゾーンで共有",13,"#333","middle"))
b.append(t(x+PW/2,Y+383,"リージョンをまたげる(実機確認済み)",12.5,G,"middle",True))
# panel2 nws
x=40+PW+GAP
b.append(box(x+15,Y+72,PW-30,220,"#ffffff",G,rx=8,sw=1.5,dash=True)); b.append(t(x+30,Y+90,"サブネットグループ 10.0.0.0/20(リージョン単位)",12,G))
b+= [zone(x+25,Y+100,155,185,"石狩第1ゾーン"), zone(x+200,Y+100,155,185,"石狩第2ゾーン")]
b+= [node(x+102,Y+135,"サーバー"),node(x+277,Y+135,"サーバー")]
b+= [node(x+102,Y+215,"10.0.1.0/24",G,"#e8f5e9",120),node(x+277,Y+215,"10.0.2.0/24",G,"#e8f5e9",120)]
b+= [line(x+102,Y+152,x+102,Y+198,G),line(x+277,Y+152,x+277,Y+198,G)]
b.append(arrow(x+165,Y+215,x+213,Y+215,G)); b.append(arrow(x+213,Y+215,x+165,Y+215,G))
b.append(t(x+PW/2,Y+325,"IP は DHCP、他サブネットへの経路も配布",13,"#333","middle"))
b.append(t(x+PW/2,Y+345,"同じリージョンの中だけ",12.5,R,"middle",True))
b.append(t(x+PW/2,Y+365,"(石狩 ⇔ 東京はつなげない)",12.5,R,"middle"))
b.append(t(x+PW/2,Y+383,"同一リージョンで実機確認済み",12.5,G,"middle",True))
# panel3 local router
x=40+2*(PW+GAP)
b.append(box(x+20,Y+75,160,215,"#ffffff","#90a4ae",rx=6,sw=1.2,dash=True)); b.append(t(x+100,Y+93,"プロジェクト A",12.5,"#455a64","middle",True))
b.append(box(x+200,Y+75,160,215,"#ffffff","#90a4ae",rx=6,sw=1.2,dash=True)); b.append(t(x+280,Y+93,"プロジェクト B / 別会員 ID",12,"#455a64","middle",True))
b+= [node(x+100,Y+125,"サーバー"),node(x+280,Y+125,"サーバー / VPS")]
b+= [node(x+100,Y+190,"スイッチ A",B,"#e3f2fd"),node(x+280,Y+190,"スイッチ B",B,"#e3f2fd")]
b+= [node(x+100,Y+255,"ローカルルータ",P,"#f3e5f5",120),node(x+280,Y+255,"ローカルルータ",P,"#f3e5f5",120)]
b+= [line(x+100,Y+142,x+100,Y+173,B),line(x+280,Y+142,x+280,Y+173,B),line(x+100,Y+207,x+100,Y+238,P),line(x+280,Y+207,x+280,Y+238,P)]
b.append(line(x+160,Y+255,x+220,Y+255,P,4)); b.append(t(x+190,Y+310,"↑ ピア接続(L3)",13,P,"middle",True))
b.append(t(x+PW/2,Y+325,"セグメントは別々(例: 172.16.1.0/24 と 172.16.2.0/24)",12.5,"#333","middle"))
b.append(t(x+PW/2,Y+345,"ブリッジ済みのスイッチにはつなげない",12.5,R,"middle",True))
b.append(t(x+PW/2,Y+383,"机上(実機未検証)",12.5,O,"middle",True))
b.append(t(40,530,"料金(税込・月額): ブリッジ 2,750 円 + 各ゾーンのスイッチ 2,200 円 / サブネットグループ 550 円 + サブネット 1,100 円 / ローカルルータ 1 台 2,750 円 + 接続先のスイッチ",13,"#555"))
save("cross-zone-three-ways",W,H,"".join(b))

# ---- 図2: 要件 × 手段 ----
W,H=1230,500
b=[t(40,48,"要件から選ぶ: どの手段で、どこまでつなげるか",22,bold=True),
   t(40,78,"○ できる / × できない / △ 条件付き。公式マニュアル(2026-12-10 確認)と、このリポジトリの実機検証による",15,"#555")]
cols=["ブリッジ接続","ネットワークスイート","ローカルルータ"]
rows=[("同じリージョンの別ゾーン",["○","○","○"],["実機確認済み","実機確認済み・最安","机上"]),
      ("リージョンをまたぐ(東京 ⇔ 石狩)",["○","×","△"],["実機確認済み","ジャンクション機能は予定","マニュアルに記載あり・未検証"]),
      ("同じ IP セグメントのまま延ばす(L2)",["○","×","×"],["","L3","L3"]),
      ("別プロジェクト・別会員 ID と接続",["×","×","○"],["同一会員・同一プロジェクトのみ","","ピア接続"]),
      ("さくらの VPS・専用サーバ PHY と接続",["×","×","○"],["","",""]),
      ("IP の配布(DHCP)・経路の自動設定",["×","○","×"],["OS で設定","","スタティックルート"])]
X0=40; CW0=330; CW=270; Y0=110; RH=58
b.append(box(X0,Y0,CW0,40,"#eef2f7","#b0bec5",rx=0,sw=1)); b.append(t(X0+14,Y0+26,"要件",15,"#263238",bold=True))
for j,c in enumerate(cols):
    x=X0+CW0+j*CW; b.append(box(x,Y0,CW,40,"#eef2f7","#b0bec5",rx=0,sw=1)); b.append(t(x+CW/2,Y0+26,c,15,"#263238","middle",True))
for i,(req,marks,notes) in enumerate(rows):
    y=Y0+40+i*RH
    b.append(box(X0,y,CW0,RH,"#ffffff","#cfd8dc",rx=0,sw=1)); b.append(t(X0+14,y+35,req,14.5,"#222"))
    for j,(m,n) in enumerate(zip(marks,notes)):
        x=X0+CW0+j*CW; col={"○":G,"×":R,"△":O}[m]; fill={"○":"#f1f8e9","×":"#fff5f5","△":"#fff8e1"}[m]
        b.append(box(x,y,CW,RH,fill,"#cfd8dc",rx=0,sw=1))
        b.append(t(x+(40 if n else CW/2),y+(37 if True else 0),m,24,col,"middle",True))
        if n: b.append(t(x+70,y+35,n,12.5,"#444"))
save("cross-zone-matrix",W,H,"".join(b))
print("ok")
