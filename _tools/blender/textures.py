from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
import os; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')+'/'; os.makedirs(D,exist_ok=True)
SER='/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
SERB='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
SANS='/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
random.seed(4)
# laptop screen: Word-like window
W,H=1600,1000
im=Image.new('RGB',(W,H),(226,229,234)); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,70],fill=(43,87,154))
d.text((30,18),'Курсовая_работа_финал.docx — Word',font=ImageFont.truetype(SANS,30),fill='white')
d.rectangle([0,70,W,150],fill=(243,243,243))
for i,t in enumerate(['Файл','Главная','Вставка','Макет','Ссылки']):
    d.text((30+i*150,95),t,font=ImageFont.truetype(SANS,26),fill=(60,60,60))
px0,px1=360,1240
d.rectangle([px0,180,px1,H],fill='white')
f=ImageFont.truetype(SERB,34); d.text((px0+90,230),'ВВЕДЕНИЕ',font=f,fill='black')
fs=ImageFont.truetype(SER,24)
y=300
txt=('Актуальность темы исследования обусловлена тем, что в современных условиях '
     'организации всё чаще сталкиваются с необходимостью повышения эффективности '
     'управления персоналом. Цель работы — проанализировать систему мотивации '
     'и разработать предложения по её совершенствованию.').split()
line=''; lines=[]
for w in txt*3:
    if d.textlength(line+' '+w,font=fs)>px1-px0-180: lines.append(line); line=w
    else: line=(line+' '+w).strip()
for i,l in enumerate(lines[:18]):
    d.text((px0+90+(40 if i in(0,7,13) else 0),y),l,font=fs,fill=(25,25,25)); y+=40
d.rectangle([0,H-40,W,H],fill=(43,87,154)); d.text((20,H-34),'Страница 34 из 34   Слов: 8 412',font=ImageFont.truetype(SANS,22),fill='white')
im.save(D+'screen.png')
# title page
W,H=1240,1754
im=Image.new('RGB',(W,H),(250,249,245)); d=ImageDraw.Draw(im)
def c(t,y,s,b=False):
    f=ImageFont.truetype(SERB if b else SER,s); w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=(20,20,20))
c('Министерство образования',120,38); c('КГБПОУ «Колледж»',175,38)
c('КУРСОВАЯ РАБОТА',640,72,True); c('по дисциплине «Менеджмент»',740,40)
c('Тема: Мотивация персонала организации',800,40)
for i,t in enumerate(['Выполнил: студент 3 курса','Проверил: преподаватель']):
    d.text((680,1180+i*60),t,font=ImageFont.truetype(SER,34),fill=(30,30,30))
c('2026',1600,38)
im.save(D+'title.png')
# window night: sky gradient + snowy roofs + lit windows
W,H=1600,1200
im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
for y in range(H):
    t=y/H; d.line([(0,y),(W,y)],fill=(int(8+20*t),int(14+30*t),int(38+40*t)))
for i in range(120):
    x,y=random.randrange(W),random.randrange(int(H*.5)); r=random.choice([1,1,2])
    d.ellipse([x-r,y-r,x+r,y+r],fill=(200,210,240))
# far buildings
x=0
while x<W:
    bw=random.randint(140,260); bh=random.randint(300,620); top=H-bh
    d.rectangle([x,top,x+bw,H],fill=(14,18,30))
    d.rectangle([x,top-10,x+bw,top+8],fill=(200,210,225))  # snow on roof
    for wy in range(top+40,H-40,60):
        for wx in range(x+20,x+bw-30,45):
            if random.random()<.28: d.rectangle([wx,wy,wx+20,wy+30],fill=random.choice([(255,196,110),(255,170,80),(255,220,160)]))
    x+=bw+random.randint(5,30)
im=im.filter(ImageFilter.GaussianBlur(7))
im.save(D+'window.png')
print('ok')
