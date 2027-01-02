# Custom block lettering for the name. Every letter fills its full box, so nothing (A V, A Y) leaves a hole.
def L(ch,w,c=12,v=27,h=21):
    a,b=w-v,w-c; m=w/2
    return {
    "A":f"M0 100V{c}L{c} 0H{b}L{w} {c}V100H{a}V73H{v}V100ZM{v} {h}V{73-h+1}H{a}V{h}Z",
    "R":f"M0 0H{b}L{w} {c}V47L{w-9} 57L{w} 67V100H{a}V72H{v}V100H0ZM{v} {h}V52H{a}V{h}Z",
    "N":f"M0 0H{v+6}L{a} 58V0H{w}V100H{a-6}L{v} 42V100H0Z",
    "V":f"M0 0H{v}V47L{m} 73L{a} 47V0H{w}V58L{m+17} 100H{m-17}L0 58Z",
    "S":f"M{c} 0H{w}V{h}H{v}V39H{b}L{w} {39+c}V{100-c}L{b} 100H0V{100-h}H{a}V61H{c}L0 {61-c}V{c}Z",
    "I":f"M0 0H{v}V100H0Z",
    "D":f"M0 0H{b}L{w} {c}V{100-c}L{b} 100H0ZM{v} {h}V{100-h}H{a}V{h}Z",
    "H":f"M0 0H{v}V39H{a}V0H{w}V100H{a}V61H{v}V100H0Z",
    "Y":f"M0 0H{v}V39H{a}V0H{w}V{61-c}L{b} 61H{m+v/2}V100H{m-v/2}V61H{c}L0 {61-c}Z",
    "E":f"M0 0H{w}V{h}H{v}V39H{w-8}V61H{v}V{100-h}H{w}V100H0Z"}[ch]
def lockup(rows,width=640,gap=5,lead=7,base=88):
    """all rows share height and stroke weight; letter width flexes so both rows end flush"""
    n=lambda r:sum(c!="I" for c in r); need=lambda r,w:n(r)*w+r.count("I")*27+gap*(len(r)-1)
    tot=max(need(r,base) for r in rows); k=width/tot; out=""; H=len(rows)*100+(len(rows)-1)*lead
    for i,r in enumerate(rows):
        w=(tot-r.count("I")*27-gap*(len(r)-1))/n(r); x=-tot/2
        for c in r:
            out+=f'<path fill-rule="evenodd" transform="translate({x:.1f} {i*(100+lead)-H/2:.1f})" d="{L(c,w)}"/>'; x+=(27 if c=="I" else w)+gap
    return f'<g transform="scale({k:.4f})">{out}</g>'
