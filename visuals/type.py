from PIL import Image,ImageDraw
s=4
a=Image.new('L',(1240*s,180*s))
d=ImageDraw.Draw(a)
x=10
def poly(*p):
 d.polygon([((x+u)*s,(v+10)*s) for u,v in p],255)
def box(l,t,r,b,rad=0,c=255):
 d.rounded_rectangle(((x+l)*s,(10+t)*s,(x+r)*s,(10+b)*s),rad*s,c)
for letter in 'BENT TIME':
 if letter=='B':
  box(0,0,140,57,21);box(0,42,144,100,21);box(0,0,37,100)
  box(35,22,104,39,7,0);box(35,60,108,78,7,0)
  x+=144
 if letter=='E':
  box(0,0,128,24);box(0,0,36,100);box(0,38,113,60);box(0,76,128,100);x+=128
 if letter=='N':
  poly((0,0),(48,0),(115,64),(115,0),(150,0),(150,100),(102,100),(35,36),(35,100),(0,100));x+=150
 if letter=='T':
  box(0,0,139,26);box(50,0,89,100);x+=139
 if letter=='I':
  box(0,0,38,100);x+=38
 if letter=='M':
  poly((0,0),(55,0),(88,57),(122,0),(176,0),(176,100),(141,100),(141,34),(102,100),(74,100),(35,34),(35,100),(0,100));x+=176
 if letter==' ': x+=36
 x+=10
a=a.transform(a.size,Image.Transform.AFFINE,(1,.225,-26*s,0,1,0),resample=Image.Resampling.BICUBIC)
a=a.crop(a.getbbox())
out=Image.new('L',(2048,2048))
out.paste(a.resize((1656,159),Image.Resampling.LANCZOS),(196,945))
out.save('title.png')
open('type.raw','wb').write(out.tobytes())

