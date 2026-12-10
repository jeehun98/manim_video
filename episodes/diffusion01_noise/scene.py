"""Portrait explainer for Gaussian corruption and score-based generation."""
import json
import os
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Create, Dot, ImageMobject, Line, MathTex, Rectangle, Scene,
    Text, ValueTracker, VGroup, VMobject, config, linear, smooth,
)
from PIL import Image

ROOT = Path(__file__).resolve().parent
config.pixel_width = int(os.environ.get("VIDEO_WIDTH", 1080))
config.pixel_height = int(os.environ.get("VIDEO_HEIGHT", 1920))
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 30
config.background_color = "#0A101A"

INK, MUTED, PANEL = "#EEF3F9", "#A4B7CC", "#142032"
CYAN, MINT, VIOLET, GOLD = "#69CDEC", "#66E0BB", "#BAA1FF", "#F8CD80"
N = 192
FORWARD = r"x_t=a_t x_0+b_t\varepsilon"
LOSS = r"\mathcal L=\mathbb E\left[\|\varepsilon_\theta(x_t,t)-\varepsilon\|^2\right]"
MEAN = r"\varepsilon^*(x_t,t)=\mathbb E[\varepsilon\mid x_t,t]"
SCORE = r"\varepsilon^*(x_t,t)=-b_t\nabla_{x_t}\log p_t(x_t)"
SDE = r"dX_t=[f-g^2\nabla\log p_t]dt+g\,d\bar W_t"
ODE = r"\frac{dX_t}{dt}=f-\tfrac12g^2\nabla\log p_t"
TITLES = (
    "무작위 노이즈에서 이미지로", "이미지에 노이즈 더하기", "이미지에 노이즈 더하기",
    "학습 데이터 만들기", "추가한 노이즈와 예측값", "예측 오차 줄이기",
    "학습에서 생성으로", "정규분포에서 출발", "보정을 반복하면",
    "다른 초기 노이즈", "시드와 재현성", "프롬프트를 조건으로",
    "같은 노이즈, 다른 프롬프트", "확산 모델의 두 과정",
    "이미지를 확률공간의 점으로", "노이즈 예측과 스코어",
    "확률분포 사이의 변환", "노이즈에 숨어 있는 수학",
)


def pt(x, y):
    return np.array([x, y, 0.0])


def label(value, x, y, size=32, color=INK, width=7.4):
    item = Text(value, font="Malgun Gothic", color=color, font_size=size, line_spacing=.86)
    if item.width > width:
        item.scale_to_fit_width(width)
    return item.move_to(pt(x, y))


def math(value, x, y, scale=1.0, color=INK, width=7.4):
    item = MathTex(value, color=color).scale(scale)
    if item.width > width:
        item.scale_to_fit_width(width)
    return item.move_to(pt(x, y))


def box(title, x, y, w, h, accent=MUTED, size=31):
    return VGroup(Rectangle(width=w, height=h, color=accent, stroke_width=1.5,
                            fill_color=PANEL, fill_opacity=1).move_to(pt(x, y)),
                  label(title, x, y, size, accent, w-.18))


def arrow(x0,y0,x1,y1,color=MINT):
    return Arrow(pt(x0,y0), pt(x1,y1), color=color, buff=0, stroke_width=3,
                 max_tip_length_to_length_ratio=.27)


def tile(pixels, x, y, size):
    return ImageMobject(pixels).scale_to_fit_width(size).move_to(pt(x,y))


def gaussian(seed):
    return np.random.default_rng(seed).normal(size=(N,N,3)).astype(np.float32)


def raster(image, epsilon, angle):
    # x0 in [-1,1]; the affine display conversion clips only the rendered image.
    signal = image*(2/255)-1
    value = np.cos(angle)*signal+np.sin(angle)*epsilon
    return np.rint(np.clip((value+1)*127.5,0,255)).astype(np.uint8)


def noise_pixels(epsilon):
    return np.rint(np.clip(127.5+42*epsilon,0,255)).astype(np.uint8)


def curve(points, color):
    return VMobject(stroke_color=color, stroke_width=3).set_points_as_corners(points)


class DiffusionNoiseShort(Scene):

    def morph(self, duration, image, epsilon, start, end, y, size, meters=False):
        axis = np.linspace(start,end,51)
        frames = [raster(image,epsilon,a) for a in axis]
        shot = tile(frames[0],0,y,size)
        position = ValueTracker(0)
        self.add(shot)
        if meters:
            for yy, name, color in ((-2.03,"원본 계수",CYAN),(-2.87,"노이즈 계수",VIOLET)):
                self.add(label(name,-2.55,yy,25,color),
                         Line(pt(-1.33,yy),pt(2.62,yy),color=PANEL,stroke_width=10))
            bars = VGroup(Line(pt(-1.33,-2.03),pt(2.62,-2.03),color=CYAN,stroke_width=8),
                          Line(pt(-1.33,-2.87),pt(2.62,-2.87),color=VIOLET,stroke_width=8))
            self.add(bars)

            def move_bars(group):
                angle=start+(end-start)*position.get_value()
                for bar, fraction, yy in zip(group,(np.cos(angle),np.sin(angle)),(-2.03,-2.87)):
                    bar.put_start_and_end_on(pt(-1.33,yy),pt(-1.33+3.95*max(.0001,fraction),yy))

            bars.add_updater(move_bars)

        def replace_pixels(image_mobject):
            index=min(50, round(position.get_value()*50))
            image_mobject.pixel_array[:,:,:3]=frames[index]

        shot.add_updater(replace_pixels)
        self.play(position.animate.set_value(1),run_time=duration,rate_func=smooth)
        shot.clear_updaters()
        if meters:
            bars.clear_updaters()

    def dataset(self, duration):
        for x,name in zip((-2.45,0,2.45),("원본","노이즈가 섞인 이미지","사용한 노이즈")):
            self.add(label(name,x,4.63,24,MUTED,2.30))
        for i,(key,y,angle) in enumerate(zip(("tabby","dog","apple"),(3.10,.63,-1.84),(.48,.81,1.14))):
            image=self.images[key]
            epsilon=gaussian(52+i)
            self.add(tile(image,-2.45,y,2.16),tile(raster(image,epsilon,angle),0,y,2.16),
                     tile(noise_pixels(epsilon),2.45,y,2.16))
        self.add(math(FORWARD,0,-3.62,1.07))
        self.wait(duration)

    def training(self, duration, show_loss):
        prediction=gaussian(124)
        self.add(tile(raster(self.images["tabby"],self.eps,.76),-2.85,2.8,1.67),
                 box("노이즈 예측 모델",0,2.8,2.57,1.38,VIOLET,25),
                 tile(noise_pixels(prediction),2.85,2.8,1.67),
                 arrow(-1.87,2.8,-1.36,2.8),arrow(1.37,2.8,1.87,2.8),
                 label("입력",-2.85,1.77,25),label("예측 예시",2.85,1.77,25,VIOLET),
                 tile(noise_pixels(self.eps),-2.48,.06,1.39),
                 label("정답 노이즈",-2.48,-1.02,25),
                 arrow(-1.63,.06,-1.16,.06,GOLD),arrow(2.85,1.45,1.08,.40,GOLD),
                 box("제곱오차",0,.06,2.2,1.15,GOLD),math(LOSS,0,-3.75,.88))
        if show_loss:
            xs=np.linspace(-1.5,2.85,11)
            ys=-2.98+1.55*np.array([1,.64,.78,.41,.49,.28,.33,.16,.20,.13,.08])
            self.add(Line(pt(-1.55,-3.04),pt(3,-3.04),color=MUTED),
                     Line(pt(-1.55,-3.04),pt(-1.55,-1.34),color=MUTED),
                     label("학습 손실 예시",1,-1.37,25,MUTED))
            self.play(Create(curve(list(map(pt,xs,ys)),MINT)),run_time=3)
            duration-=3
        self.wait(duration)

    def normal(self):
        xs=np.linspace(-3,3,90)
        ys=1.96+1.72*np.exp(-xs**2/2)
        self.add(curve(list(map(pt,xs,ys)),CYAN),Line(pt(-3.15,1.96),pt(3.15,1.96),color=MUTED),
                 arrow(0,1.56,0,.96),tile(noise_pixels(self.eps),0,-.78,2.81),
                 math(r"x_T\sim\mathcal N(0,I)",0,-3.02,1.21))
        for x in range(-3,4):
            self.add(label(str(x),x,1.74,20,MUTED))

    def cases(self, duration, mode):
        if mode=="prompt":
            self.add(tile(noise_pixels(self.eps),0,3.47,1.65),
                     label("같은 초기 노이즈",0,2.36,27,CYAN),
                     Line(pt(0,2.01),pt(0,1.57),color=MUTED),
                     Line(pt(-2.53,1.57),pt(2.53,1.57),color=MUTED))
            for x,name,key in zip((-2.53,0,2.53),("눈 덮인 숲","사이버펑크 도시","유화"),("snow","city","oil")):
                self.add(arrow(x,1.56,x,.97),label(name,x,.56,23,GOLD,2.3),
                         tile(self.images[key],x,-1.02,2.36))
        else:
            same=mode=="repeat"
            centers=(-1.88,1.88) if same else (-2.52,0,2.52)
            size=3.14 if same else 2.32
            seeds=(42,42) if same else (42,123,2026)
            keys=("tabby","tabby") if same else ("tabby","white","black")
            for x,seed,key in zip(centers,seeds,keys):
                self.add(label(f"Seed {seed}",x,4.48,26,GOLD),
                         tile(noise_pixels(gaussian(seed)),x,2.55,size),
                         arrow(x,.77,x,.11),tile(self.images[key],x,-1.74,size))
        self.add(label("AI 생성 이미지로 보여주는 개념도",0,-3.83,24,MUTED))
        self.wait(duration)

    def prompt(self):
        self.add(box("눈 덮인 숲에 앉은 고양이",0,3.92,6.4,.82,GOLD),
                 arrow(0,3.44,0,2.94,GOLD),box("텍스트 인코더",0,2.51,3.7,.77,GOLD),
                 math(r"c",0,1.57,1.2,GOLD),arrow(0,1.20,0,.68,GOLD),
                 tile(noise_pixels(self.eps),-2.83,-.25,1.48),arrow(-1.98,-.25,-1.42,-.25),
                 box("노이즈 예측",0,-.25,2.65,1.43,VIOLET,26),arrow(1.42,-.25,1.98,-.25),
                 tile(noise_pixels(gaussian(124)),2.83,-.25,1.48),
                 math(r"x_t",-2.83,-1.39),math(r"\hat\varepsilon",2.83,-1.39),
                 math(r"\varepsilon_\theta(x_t,t)\;\longrightarrow\;\varepsilon_\theta(x_t,t,c)",
                      0,-2.94,1.01))

    def overview(self):
        for y,title,key,color in ((2.77,"순방향 확산","tabby",CYAN),(-1.04,"역방향 생성 · 개념도","snow",MINT)):
            self.add(label(title,0,y+1.40,28,color))
            angles=(0,.63,1.10,np.pi/2)
            if y<0:
                angles=angles[::-1]
            for i,(angle,x) in enumerate(zip(angles,(-2.84,-.95,.95,2.84))):
                self.add(tile(raster(self.images[key],self.eps,angle),x,y,1.46))
                if i<3:
                    self.add(arrow(x+.77,y,x+1.11,y,color))

    def vector_space(self, duration):
        self.add(tile(self.images["tabby"],-2.60,1.44,2.17),arrow(-1.43,1.44,-.88,1.44),
                 math(r"\begin{bmatrix}x_1\\x_2\\\vdots\\x_d\end{bmatrix}",0,1.44,1.07),
                 arrow(.82,1.44,1.37,1.44),math(r"x\in\mathbb R^d",0,-1.22,1.33,CYAN),
                 label("이미지",-2.60,-.27,25),label("벡터",0,-.27,25),
                 label("공간의 점",2.61,-.27,25))
        for dx,dy in ((1,0),(0,1),(-.65,-.54)):
            self.add(Line(pt(2.35,1.10),pt(2.35+dx,1.10+dy),color=MUTED))
        self.add(Dot(pt(2.87,1.79),color=CYAN,radius=.09))
        self.wait(duration)

    def coordinate_lines(self, center):
        self.add(Line(pt(-3.63,center),pt(3.63,center),color=PANEL,stroke_width=2),
                 Line(pt(0,center-2.57),pt(0,center+2.57),color=PANEL,stroke_width=2))

    def score_field(self, duration):
        self.coordinate_lines(1.58)
        means=np.array([[-1.76,0],[1.76,0]])
        sigma=.71
        horizontal = np.linspace(-3.55, 3.55, 260)
        peaks = np.exp(-((horizontal[:,None]-means[:,0])/sigma)**2/2).sum(axis=1)
        for density in (.17,.38,.68):
            valid = np.flatnonzero(peaks >= density)
            lobes = np.split(valid, np.flatnonzero(np.diff(valid)>1)+1)
            for lobe in lobes:
                height = sigma*np.sqrt(2*np.log(peaks[lobe]/density))
                x = horizontal[lobe]
                boundary = [pt(xx,1.58+h) for xx,h in zip(x,height)]
                boundary.extend(pt(xx,1.58-h) for xx,h in zip(x[::-1],height[::-1]))
                self.add(curve(boundary+[boundary[0]],"#27485C").set_stroke(width=1.4))
        field=VGroup()
        for x in np.linspace(-3.35,3.35,13):
            for y in np.linspace(-2.15,2.15,9):
                delta=means-np.array([x,y])
                weights=np.exp(-np.sum(delta**2,axis=1)/(2*sigma**2))
                score=(weights@delta)/(weights.sum()*sigma**2)
                length=np.linalg.norm(score)
                if length>.12:
                    displacement=.34*score/(.88+length)
                    field.add(arrow(x,y+1.58,x+displacement[0],y+1.58+displacement[1],MINT))
        for x in means[:,0]:
            self.add(Dot(pt(x,1.58),radius=.095,color=CYAN))
        self.add(label("두 가우시안 혼합분포의 스코어",0,4.61,28,CYAN),
                 math(MEAN,0,-1.97,1.10),math(SCORE,0,-3.07,1.08))
        self.play(Create(field),run_time=2)
        self.wait(duration-2)

    def distribution(self, duration):
        self.coordinate_lines(1.47)
        rng=np.random.default_rng(115)
        samples=np.clip(rng.normal(size=(160,2)),-2.46,2.46)
        signs=np.where(samples[:,0]>0,1,-1)
        target=samples*np.array([.34,.52])+np.column_stack((signs*1.57,np.zeros(len(signs))))
        dots=VGroup(*(Dot(radius=.042,color=CYAN if side<0 else MINT) for side in signs))
        t=ValueTracker(0)
        self.add(dots, label("2차원 분포 변환 개념도",0,4.63,27,MUTED),
                 math(r"\mathcal N(0,I)\longrightarrow p_{\mathrm{data}}",0,-1.84,1.30),
                 math(SDE,0,-2.91,1.02),label("역시간 SDE   ·   시간 t 감소",0,-3.73,24,MUTED))

        def move(group):
            alpha=t.get_value()
            for dot,(x,y) in zip(group,(1-alpha)*samples+alpha*target):
                dot.move_to(pt(x,y+1.47))

        move(dots)
        dots.add_updater(move)
        self.play(t.animate.set_value(1),run_time=duration,rate_func=smooth)
        dots.clear_updaters()

    def conclusion(self, duration):
        cards=((FORWARD,"순방향 확산",3.98,CYAN),(LOSS,"노이즈 예측",2.57,VIOLET),
               (MEAN,"조건부 기댓값",1.16,CYAN),(SCORE,"로그밀도의 기울기",-.25,MINT),
               (SDE,"역시간 SDE", -1.66,MINT),(ODE,"확률 흐름 ODE",-3.07,MINT))
        for formula,name,y,color in cards:
            self.add(label(name,0,y+.43,23,color),math(formula,0,y-.13,.90))
        self.wait(duration)

    def construct(self):
        keys=("tabby","white","black","dog","apple","snow","city","oil")
        self.images={key:np.asarray(Image.open(ROOT/"assets"/f"{key}.png").convert("RGB")
                                    .resize((N,N),Image.Resampling.LANCZOS),dtype=np.uint8)
                     for key in keys}
        self.eps=gaussian(42)
        cues=json.loads((ROOT/"timing.json").read_text(encoding="utf-8"))["cues"]
        review=os.environ.get("DIFFUSION_REVIEW")
        selected={int(i) for i in review.split(",")} if review else range(len(cues))
        for i,cue in enumerate(cues):
            if i not in selected:
                continue
            self.clear()
            duration=cue["end"]-cue["start"]
            caption=label(cue["caption"],-.12,-5.82,33,INK,6.85)
            assert caption.get_bottom()[1] > -7 and caption.get_top()[1] < -4.6
            self.add(label(TITLES[i],0,6.43,41,width=7.65),caption)
            if i in (0,1,2,8):
                reverse=i in (0,8)
                if reverse:
                    self.add(label("역방향 생성 개념도 · AI 생성 이미지",0,-3.36,25,MUTED))
                    if i==8:
                        self.add(box("노이즈 예측   →   보정   ↻",0,4.95,6.7,.72,VIOLET,29))
                    self.morph(duration,self.images["snow"],self.eps,np.pi/2,0,.83,5.65)
                else:
                    self.add(math(FORWARD+r",\quad a_t^2+b_t^2=1",0,4.87,.95))
                    start,end=(0,.40) if i==1 else (.40,np.pi/2)
                    self.morph(duration,self.images["tabby"],self.eps,start,end,1.32,4.94,True)
            elif i==3:
                self.dataset(duration)
            elif i in (4,5):
                self.training(duration,i==5)
            elif i in (6,7):
                self.normal()
                self.wait(duration)
            elif i in (9,10,12):
                self.cases(duration,{9:"seed",10:"repeat",12:"prompt"}[i])
            elif i==11:
                self.prompt()
                self.wait(duration)
            elif i==13:
                self.overview()
                self.wait(duration)
            elif i==14:
                self.vector_space(duration)
            elif i==15:
                self.score_field(duration)
            elif i==16:
                self.distribution(duration)
            else:
                self.conclusion(duration)
