import math
import random
from PIL import Image
from blocks import pnoise
from common import REG
from core import hx, make_ramp, mix
# 桶不另画：桶物品模型使用 Forge 的 forge:fluid_container，由桶底图与本流体的静止贴图合成。

FLUIDS={
 # id: (label, color, style)
 'omni_bio_feed':('星浆培养液','8fc46a','broth'),
 'omni_bio_10_fluid':('发酵构件液','c8b070','bubbly'),
 'omni_bio_11_fluid':('蒸馏构件液','e8dca0','clear'),
 'omni_thermal_14_fluid':('熔岩炉构件液','f08a2a','molten'),
 'omni_thermal_17_fluid':('热解炉构件液','4a3424','oil'),
 'omni_thermal_18_fluid':('分馏精炼机构件液','d8a23a','clear'),
 'omni_thermal_20_brew':('相变抑制酿液','5ac8c0','potion'),
 'omni_engineering_03_fluid':('机械挤压构件液','8fc4e8','viscous'),
 'omni_engineering_26_fluid':('Naquadah 重液制备构件液','3ac87a','glow'),
 'omni_pneumatic_05_fluid':('气动炼油构件液','e0c060','clear'),
 'omni_pneumatic_06_fluid':('热气动处理构件液','dfeaf0','viscous'),
 'omni_pneumatic_07_fluid':('流体混合构件液','5aa0e8','water'),
 'omni_nuclear_05_fluid':('核工熔融构件液','e8783a','molten'),
 'omni_nuclear_07_fluid':('核工提取构件液','b8e0e0','water'),
 'omni_nuclear_08_fluid':('核工电解构件液','d8f0a0','bubbly'),
 'omni_nuclear_10_fluid':('核工化学反应构件液','e0eaee','water'),
 'omni_nuclear_12_fluid':('核工流体富集构件液','5ad8e8','glow'),
 'omni_nuclear_13_fluid':('核工离心构件液','3ab8a8','water'),
 'omni_nuclear_14_fluid':('核工浸出构件液','8a9a5a','broth'),
 'omni_nuclear_19_fluid':('亚原子液化构件液','b88af0','glow'),
 'omni_nuclear_21_fluid':('核工辐照构件液','7af04a','glow'),
 'omni_nuclear_17_fluid':('气体洗涤构件液','c8c4e0','steam'),
 'omni_nuclear_18_fluid':('核工超冷构件液','6ab8f0','cryo'),
 'omni_nuclear_24_fluid':('核聚变构件液','f08ae0','plasma'),
 'omni_nuclear_26_fluid':('核工换热构件液','f0dcc8','steam'),
 'omni_nuclear_27_fluid':('裂变沸腾构件液','c8e4f4','bubbly'),
 'omni_nuclear_28_fluid':('大型涡轮构件液','b8c0c8','steam'),
 'omni_nuclear_29_fluid':('小型蒸汽涡轮构件液','a8d0e8','water'),
 'omni_nuclear_20_melt':('稳定同位素熔体','c8e060','molten'),
 'omni_fusion_feed':('聚变氘载液','a8b8f0','glow'),
}

# Six stops per liquid. Midtones survive in a bucket, highlights stay localized.
def liquid_ramp(color, style):
    base = hx(color)
    if style == 'oil':
        return [hx(h) for h in ('211829','33212a','472e2b','614035','845640','bc8760')]
    if style == 'molten' and color != 'c8e060':
        # The two furnaces differ in temperature.
        return [hx(h) for h in (
            ('741822','af2510','e0430b','fa7814','ffb629','fff175')
            if color == 'f08a2a' else
            ('612033','9d2d29','cd4933','ec783f','ffad64','ffdfa0'))]
    shadow = hx('373054' if base[2] >= base[0] else '5c3434')
    if style in ('glow', 'plasma', 'molten'):
        shadow = mix(make_ramp(color)[1], shadow, .38)
    light = hx('faffec' if base[1] >= base[2] else 'fff4ff')
    darks = (.53, .34, .16) if style in ('glow','cryo','molten','plasma') else (.36, .23, .105)
    return [mix(base, shadow, k) for k in darks]+[base, mix(base,light,.26), mix(base,light,.65)]


def frames_tex(color, style, size, nframes, speed, seed):
    """Broad surface flecks or vertical currents, with a cyclic 16-frame phase."""
    palette = liquid_ramp(color, style)
    flow = speed == 'flow'
    # These grids wrap both spatial axes. Flow uses 2×8 veins in 4×16 currents.
    ground = pnoise(seed, 4, 1, size, 16 if flow else 4)
    vein = pnoise(seed+17, 2, 1, size, 8 if flow else 2)
    rng = random.Random(seed+48)
    seeds = [(rng.randrange(size), rng.randrange(size), rng.randrange(nframes))
             for _ in range(7 if flow else 4)]
    im = Image.new('RGBA', (size, size*nframes))
    px = im.load()
    hot = style in ('glow','plasma','molten')
    quiet = style in ('clear','oil','viscous','steam')
    for f in range(nframes):
        phase = math.tau*f/nframes
        drift = f*size//nframes if flow else 0
        y0 = f*size

        def dab(x,y,index):
            px[x%size, y0+y%size] = palette[index]

        for y in range(size):
            py = (y-drift)%size
            ay = py*math.tau/size
            for x in range(size):
                ax = x*math.tau/size
                # Slight lateral waviness in a current. Still water turns ripples in place.
                if flow:
                    pulse = .063*math.sin(4*ax+.75*math.cos(2*ay)+phase)
                    pulse += .04*math.sin(3*ay+phase-2*ax)
                else:
                    pulse = .085*math.cos(3*ay+math.sin(ax+phase)-phase)
                    pulse += .055*math.sin(2*ax+math.cos(ay-phase)+phase)
                v = (ground[py][x]-.5)*.7 + (vein[py][x]-.5)*.32 + pulse
                if hot:
                    # Keep broad dark crusts around the hottest channels.
                    value = 4.4-abs(v)*10 if style=='molten' else 3.9-abs(v)*7
                    if style == 'plasma':
                        value += .6*math.sin(ax+2*ay+phase)
                elif quiet:
                    value = 2.7+v*4
                else:
                    value = 2.6+v*5.5
                k = max(0,min(5,round(value)))
                if style=='potion' and .05 < v < .095:
                    px[x,y0+y] = hx('9bb4da')
                else:
                    dab(x,y,k)
        for n,(x,y,start) in enumerate(seeds):
            life = (f-start)%nframes
            if life>=9:
                continue
            y += drift
            strength = 4 if life in (0,1,7,8) else 5
            if style in ('broth','bubbly'):
                y -= life//3
                dab(x,y,strength)
                if 2<=life<=6:
                    dab(x+1,y,4)
                    dab(x,y+1,1)
                    dab(x+1,y+1,2)
            elif flow:
                # The taper travels with the current, including the last-to-first step.
                length = 1+min(life,8-life)+(n%2)
                for offset in range(length):
                    dab(x,y-offset, strength if offset<2 else 4)
            elif style in ('cryo','plasma','glow'):
                dab(x,y,strength)
                if 3<=life<=5:
                    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        dab(x+dx,y+dy,4)
            else:
                dab(x,y,strength)
                if 1<=life<=7:
                    dab(x-1,y,4)
                if 3<=life<=5:
                    dab(x+1,y,4)
    return im


for fid, (lab, col, style) in FLUIDS.items():
    for mode, size in (('still',16), ('flow',32)):
        def render(col=col, style=style, size=size, mode=mode, fid=fid):
            # A stable seed independent of Python's process-randomised hashes.
            seed = sum((i+1)*ord(ch) for i,ch in enumerate(fid))
            return frames_tex(col, style, size, 16, mode, seed)
        suffix = '（静止）' if mode == 'still' else '（流动）'
        REG['block/%s_%s' % (fid,mode)] = (lab+suffix, render, 'fluid_'+mode)
