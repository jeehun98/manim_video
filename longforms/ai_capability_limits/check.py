from scene import *
sheet=Image.new('RGB',(1280,1080))
for j,i in enumerate([1,11,28,45,60,85,109,116]):
 sheet.paste(frame(i,.68,.5),(j%2*640,j//2*360)) if j<6 else None
sheet.save(M/'preview.jpg',quality=94)
for x in cues:frame(x['i'],.46,.5)
print('ok')
