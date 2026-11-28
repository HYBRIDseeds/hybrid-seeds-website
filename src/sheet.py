"""Contact sheets. cands mode: one row per card with all candidates. pick mode: grid of chosen images."""
import json,os,sys,glob
from PIL import Image,ImageDraw,ImageFont
W='/workspace/spanish/ultimate/work'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else ImageFont.load_default()
def cands_sheet(ids,out,T=150):
    rows=[]
    for i in ids:
        fs=sorted(glob.glob(f'{W}/img/{i}_*.jpg'),key=lambda p:int(p.rsplit('_',1)[1][:-4]))
        rows.append((i,fs))
    cols=max([len(f) for _,f in rows]+[1])
    im=Image.new('RGB',(170+cols*(T+4),len(rows)*(T+4)),'white');d=ImageDraw.Draw(im)
    words={c['id']:c for c in json.load(open(W+'/words.json'))['cards']}
    for r,(i,fs) in enumerate(rows):
        c=words[i]; d.text((4,r*(T+4)+10),f"{i}\n{c['es']}\n[{c['en'][:20]}]",fill='black',font=F)
        for k,f in enumerate(fs):
            t=Image.open(f);t.thumbnail((T,T));im.paste(t,(170+k*(T+4),r*(T+4)))
            d.text((172+k*(T+4),r*(T+4)+2),f.rsplit('_',1)[1][:-4],fill='red',font=F)
    im.save(out)
def pick_sheet(items,out,T=170,cols=8):
    rows=(len(items)+cols-1)//cols
    im=Image.new('RGB',(cols*(T+6),rows*(T+40)),'white');d=ImageDraw.Draw(im)
    for n,(label,f) in enumerate(items):
        x,y=(n%cols)*(T+6),(n//cols)*(T+40)
        if f and os.path.exists(f):
            t=Image.open(f);t.thumbnail((T,T));im.paste(t,(x+(T-t.width)//2,y))
        d.text((x+2,y+T+2),label[:24],fill='black',font=F)
    im.save(out)
if __name__=='__main__':
    cands_sheet(sys.argv[2:],sys.argv[1])
