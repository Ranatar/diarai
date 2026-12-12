# Рисунки 6.1203 (12.12.2026): исходные PDF — Gutenberg 5740-t/images/brackets0N-de.pdf → ext/tractatus/img/b0N.png (pdftoppm -r 110).
# Запуск: python3 -I risunki_61203.py ../../ext/tractatus/img formuly
# Заменяет латинские буквы на рисунках 6.1203 тенгваром: стирает пиксели компоненты, рисует знак в центре её рамки.
import sys
sys.path.insert(0, '/home/diarai/diarai/proekty/tractatus-quenya')
from PIL import Image, ImageDraw, ImageFont
from collections import deque
import tengwar_formula as tf
ft = lambda r: ImageFont.truetype(tf.TENGW, r, layout_engine=ImageFont.Layout.RAQM)
fs = lambda r: ImageFont.truetype(tf.SARATI, r, layout_engine=ImageFont.Layout.RAQM)
ZN = {'W': ('t', chr(0xE010)), 'F': ('t', chr(0xE022)), 'p': ('t', chr(0xE003)+chr(0xE040)), 'q': ('t', chr(0xE003)+chr(0xE046)),
      'xi': ('s', chr(0xC0)+chr(0xD6)), 'eta': ('s', chr(0x50)+chr(0xD6))}  # ξ — n̲a (знак автора, во всех положениях), η — m̲a (как 6.01; по проверке 12.12)
def komp(im):
    W,H=im.size; px=im.load(); seen=bytearray(W*H); out={}
    for y in range(H):
        for x in range(W):
            if px[x,y]<128 and not seen[y*W+x]:
                q=deque([(x,y)]); seen[y*W+x]=1; pts=[]
                while q:
                    a,b=q.popleft(); pts.append((a,b))
                    for da in(-1,0,1):
                        for db in(-1,0,1):
                            c,d=a+da,b+db
                            if 0<=c<W and 0<=d<H and not seen[d*W+c] and px[c,d]<128:
                                seen[d*W+c]=1; q.append((c,d))
                if len(pts)>15:
                    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
                    out[(min(xs),min(ys))]=(pts,(min(xs),min(ys),max(xs),max(ys)))
    return out
def run(vhod, vyhod, metki, masht=1.3):
    im=Image.open(vhod).convert('L'); k=komp(im); d=ImageDraw.Draw(im); px=im.load()
    for key,zn in metki.items():
        pts,(x0,y0,x1,y1)=k[key]
        for p in pts: px[p]=255
        W_,H_=im.size
        for (a,b) in pts:  # серые края (сглаживание) вокруг буквы: светлее 100 — стереть, тёмные (чужие линии) не трогать
            for da in range(-3,4):
                for db in range(-3,4):
                    c,e=a+da,b+db
                    if 0<=c<W_ and 0<=e<H_ and px[c,e]>=100: px[c,e]=255
        # заодно стереть серые края буквы в рамке, не трогая чужие компоненты
        vid,t=ZN[zn]; h=int((y1-y0)*masht); cy=(y0+y1)//2; cx=(x0+x1)//2
        if (y1-y0) > 1.5*(x1-x0):  # высокий ξ с хвостом (рис. 3): мерить по ширине, центр — на строке
            h=int((x1-x0)*1.5); cy=y0+int((x1-x0)*0.68); cx=x0+int((x1-x0)*0.3)
        f=ft(h) if vid=='t' else fs(int(h*0.9))
        d.text((cx,cy), t, font=f, fill=0, anchor='mm')
    im.save(vyhod); print(vyhod, len(metki))
M = {
 1: {(7,111):'W',(145,114):'F',(538,115):'W',(660,116):'F',(73,122):'p',(608,127):'q'},
 2: {(318,7):'F',(8,148):'W',(130,154):'F',(523,159):'W',(652,159):'F',(60,167):'p',(592,173):'q',(344,297):'W'},
 3: {(248,27):'W',(113,423):'W',(361,425):'xi',(463,427):'F',(329,824):'F'},
 4: {(260,7):'W',(7,151):'W',(659,155):'F',(109,156):'F',(62,159):'xi',(507,160):'W',(583,168):'eta',(391,316):'F'},
 5: {(555,11):'F',(448,67):'W',(106,234):'W',(638,342):'F',(493,359):'W',(552,375):'p',(177,402):'F',(12,424):'W',(105,435):'q',(84,573):'F',(542,639):'F',(626,734):'W'},
}
if __name__=='__main__':
    src, dst = sys.argv[1], sys.argv[2]
    for i,m in M.items():
        run('%s/b0%d.png'%(src,i), '%s/6.1203-%d.png'%(dst,i), m)
