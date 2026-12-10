import cairosvg
OUT=__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
F="font-family=\"'Noto Sans CJK JP','Noto Sans JP',sans-serif\""
def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def t(x,y,s,size=15,fill="#222",anchor="start",bold=False):
    fw='font-weight="700"' if bold else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {fw} {F}>{esc(s)}</text>'
def box(x,y,w,h,fill,stroke,rx=8,sw=1.5,dash=False):
    d=' stroke-dasharray="6,4"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
def line(x1,y1,x2,y2,color,w=3,dash=False):
    d=' stroke-dasharray="7,5"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"{d}/>'
def arrow(x1,y1,x2,y2,color,dash=False,w=2.5):
    d=' stroke-dasharray="7,5"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}" marker-end="url(#a{color[1:]})"{d}/>'
G="#2e7d32"; R="#c62828"; B="#1565c0"; GR="#757575"; O="#ef6c00"; P="#6a1b9a"
def save(name,w,h,body):
    m="<defs>"+"".join(f'<marker id="a{c[1:]}" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for c in [G,R,B,GR,O,P])+"</defs>"
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="#ffffff"/>{m}{body}</svg>'
    open(f"{OUT}/src/{name}.svg","w").write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=f"{OUT}/{name}.png", output_width=w*2)
