# Static Manim cover using the original episode's lens renderer and photometer.
from scene import *
ink(B); c.paint()
cx=514
gain=sky(cx,1245,884,301,.57,0,True,True)
sky(cx,635,348,301,.57,0,False)
label(cx,132,'우주에서 가장 거대한 돋보기, 중력렌즈',G,40)
label(cx,262,'행렬식이 0에 가까워지면',W,77)
label(cx,381,'은하가 밝아진다',W,100)
ln((132,634),(344,634),M,2,.56)
ln((684,634),(894,634),M,2,.56)
label(231,584,'허블 M74',M,38)
label(793,584,'총광량',M,38)
num(793,691,'× 1',W,56)
label(231,686,'원본',W,40)
vec((cx,815),(cx,868),G,5)
label(cx,1161,'총광량',W,44)
num(cx,1263,f'× {gain:.2f}',G,88)
label(cx,1359,'점질량 모형',M,34)
label(cx,1713,'M74   ·   ESA/Hubble & NASA, R. Chandar',M,28)
c.get_target().flush()
im=Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX')
im.save(ex/'lens01_determinant.png')
im.resize((414,736)).save(work/'det_thumb.jpg',quality=96)
print(gain)


