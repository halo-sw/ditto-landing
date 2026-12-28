"""오브제의 눈에 보이는 크기를 맞춘다. 긴 변이 아니라 면적을 보고, 꽉 찬 것은 줄이고 가는 것은 그대로 둔다.
원본(긴 변 456)은 design/objects/랜딩용 원본 480 에 두고, 늘 원본에서 다시 만든다. 쓰는 법: python scripts/size_objects.py <원본 폴더>"""
import sys, glob, os, numpy as np
from PIL import Image
NUDGE = {}   # 면적만으로 어색한 것은 여기서 곱한다
for p in sorted(glob.glob(os.path.join(sys.argv[1], "*.webp"))):
    k = os.path.basename(p)[:-5]; i = Image.open(p).convert("RGBA"); area = (np.array(i)[..., 3] > 40).mean()
    f = min(1, max(.68, (.30 / area) ** .42)) * NUDGE.get(k, 1)
    box = i.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox(); c = i.crop(box); c = c.resize((round(c.width * f), round(c.height * f)), Image.LANCZOS)
    o = Image.new("RGBA", (480, 480)); o.paste(c, ((480 - c.width) // 2, (480 - c.height) // 2)); o.save(f"assets/home/obj/{k}.webp", quality=90, method=6)
    print(k, round(f, 2), end="  ")
