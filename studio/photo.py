"""Local-only paper correction and suggested privacy masks, never sends images."""
import base64
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'.git/studio-local/lib'))
import cv2 as cv
import numpy as np
from PIL import Image


def canvas(url):
    if not isinstance(url,str) or not url.startswith('data:image/png;base64,'):
        raise ValueError('image')
    with Image.open(BytesIO(base64.b64decode(url.split(',',1)[1],validate=True)),formats=['PNG']) as im:
        if max(im.size)>2400 or min(im.size)<32:
            raise ValueError('dimensions')
        a=im.convert('RGBA')
        if not a.getbbox():
            raise ValueError('blank')
        return a


def scaled(a,limit):
    scale=min(1,limit/max(a.shape[:2]))
    return cv.resize(a,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA) if scale<1 else a


def paper(rgb):
    a=scaled(rgb,1000)
    h,w=a.shape[:2]
    gray=cv.GaussianBlur(cv.cvtColor(a,cv.COLOR_RGB2GRAY),(5,5),0)
    edges=cv.morphologyEx(cv.Canny(gray,35,105),cv.MORPH_CLOSE,np.ones((5,5),np.uint8))
    contours=cv.findContours(edges,cv.RETR_LIST,cv.CHAIN_APPROX_SIMPLE)[0]
    for c in sorted(contours,key=cv.contourArea,reverse=True)[:8]:
        fraction=cv.contourArea(c)/(w*h)
        if fraction<.55 or fraction>.965:
            continue
        poly=cv.approxPolyDP(c,.018*cv.arcLength(c,True),True)
        if len(poly)!=4 or not cv.isContourConvex(poly):
            continue
        p=poly[:,0,:].astype(np.float32)
        p=p[np.argsort(np.arctan2(*(p-p.mean(0)).T[::-1]))]
        p=np.roll(p,-np.argmin(p.sum(1)),axis=0)
        if min(p[:,0].min(),p[:,1].min(),w-p[:,0].max(),h-p[:,1].max())<3:
            continue
        v=np.roll(p,-1,axis=0)-p
        v/=np.linalg.norm(v,axis=1)[:,None]
        if np.max(np.abs((v*np.roll(v,1,axis=0)).sum(1)))>.31:
            continue
        # Require a visible paper-to-background transition on all four sides.
        center=p.mean(0)
        def border(factor):
            q=(np.linspace(p,np.roll(p,-1,axis=0),61)-center)*factor+center
            u,v=np.rint(q).astype(int).transpose(2,0,1)
            return gray[v.clip(0,h-1),u.clip(0,w-1)].astype(float)
        if min(np.median(border(.976)-border(1.024),axis=0))<14:
            continue
        p=(center+(p-center)*1.012)*np.array([rgb.shape[1]/w,rgb.shape[0]/h],np.float32)
        d=np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1)
        width,height=round(max(d[0],d[2])),round(max(d[1],d[3]))
        dest=np.float32([[0,0],[width-1,0],[width-1,height-1],[0,height-1]])
        return scaled(cv.warpPerspective(rgb,cv.getPerspectiveTransform(p,dest),(width,height),
                                        borderMode=cv.BORDER_REPLICATE),2400)
    return rgb


def light(rgb):
    # A bounded, channel-independent gain in light neutral paper areas.
    small=scaled(rgb,320)
    low=small.min(2)
    white=(low>165)&(small.max(2)-low<30)
    if white.mean()<.18:
        return rgb
    vals=low[white]
    goal=np.percentile(vals,93)
    if goal<213 or goal-np.percentile(vals,10)<13:
        return rgb
    bg=cv.GaussianBlur(cv.dilate(low,np.ones((15,15),np.uint8)),(0,0),8)
    gain=(goal/np.maximum(bg,1)-1).clip(0,.13)
    gain=cv.resize(gain,(rgb.shape[1],rgb.shape[0]))
    strength=((rgb.min(2).astype('float32')-70)/100).clip(0,1)
    return np.clip(rgb*(1+strength*gain)[:,:,None],0,255).astype('uint8')


@lru_cache(maxsize=1)
def ocr():
    from rapidocr_onnxruntime import RapidOCR
    return RapidOCR(intra_op_num_threads=3,inter_op_num_threads=1,det_limit_side_len=1280,
                    det_db_box_thresh=.42)


def detect(im):
    flat=Image.new('RGB',im.size,'white')
    flat.paste(im,mask=im.getchannel('A'))
    a=scaled(np.asarray(flat),1560)
    h,w=a.shape[:2]
    boxes=[]
    def add(x,y,b,d,kind):
        pad=max(5,round(min(b,d)*.22))
        l,t=max(0,x-pad),max(0,y-pad)
        r,u=min(w,x+b+pad),min(h,y+d+pad)
        if r<=l or u<=t:
            return
        area=(r-l)*(u-t)
        for box in boxes:
            x0,y0,x1,y1=box[:4]
            inside=max(0,min(r,x1)-max(l,x0))*max(0,min(u,y1)-max(t,y0))
            if inside>area*.94:
                return
        boxes.append((l,t,r,u,kind))
    # Read upright and sideways text. Never retain OCR strings.
    for rotated in [False,True]:
        src=np.rot90(a).copy() if rotated else a
        if rotated:
            src=cv.createCLAHE(clipLimit=2,tileGridSize=(12,12)).apply(cv.cvtColor(src,cv.COLOR_RGB2GRAY))
            src=cv.cvtColor(src,cv.COLOR_GRAY2RGB)
        result,_=ocr()(src[:,:,::-1].copy(),use_cls=False,use_rec=False)
        if result is not None:
            for poly in result:
                points=np.asarray(poly,dtype=np.int32)
                if rotated:
                    points=np.stack([w-1-points[:,1],points[:,0]],1)
                x,y,b,d=cv.boundingRect(points)
                if b*d<.22*w*h:
                    add(x,y,b,d,'文字')
    # Small red rectangular marks are common on ink paintings.
    hsv=cv.cvtColor(a,cv.COLOR_RGB2HSV)
    red=(((hsv[:,:,0]<11)|(hsv[:,:,0]>168))&(hsv[:,:,1]>85)&(hsv[:,:,2]>80)).astype('uint8')
    closed=cv.morphologyEx(red,cv.MORPH_CLOSE,np.ones((4,4),np.uint8))
    for c in cv.findContours(closed,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]:
        x,y,b,d=cv.boundingRect(c)
        if not (7<=min(b,d) and max(b,d)<max(w,h)*.056 and .55<b/d<1.75):
            continue
        if min(x/w,y/h,(w-x-b)/w,(h-y-d)/h)<.21 and cv.contourArea(c)>.62*b*d:
            if .13<red[y:y+d,x:x+b].mean()<.82:
                add(x,y,b,d,'疑似印章')
    face=cv.CascadeClassifier(cv.data.haarcascades+'haarcascade_frontalface_default.xml')
    if not face.empty():
        for x,y,b,d in face.detectMultiScale(cv.cvtColor(a,cv.COLOR_RGB2GRAY),1.12,6,minSize=(42,42)):
            add(int(x),int(y),int(b),int(d),'疑似人脸')
    out=[]
    for l,t,r,u,kind in boxes:
        frame=a[max(0,t-4):min(h,u+4),max(0,l-4):min(w,r+4)]
        border=np.concatenate((frame[0],frame[-1],frame[:,0],frame[:,-1]))
        color='#%02x%02x%02x'%tuple(np.median(border,axis=0).astype(int))
        x0,y0=int(l*im.width/w),int(t*im.height/h)
        out.append([x0,y0,int(np.ceil(r*im.width/w))-x0,int(np.ceil(u*im.height/h))-y0,color,kind])
    return out


def rank_regions(image,boxes):
    # Distinguish lettering from similar-looking painted patterns.
    # Uncertain regions stay visible in the local inspector for manual review.
    import re
    rgb=np.asarray(image.convert('RGB'))
    h,w=rgb.shape[:2]
    primary=[]
    for b in boxes:
        x,y,bw,bh,_,kind=b
        crop=rgb[y:y+bh,x:x+bw]
        gray=(cv.cvtColor(crop,cv.COLOR_RGB2HSV)[:,:,1]<78).mean()
        near=min(x/w,y/h,(w-x-bw)/w,(h-y-bh)/h)<.13
        ratio=max(bh/bw,bw/bh)
        likely=False
        if kind=='文字':
            sample=np.rot90(crop) if bh>bw*1.35 else crop
            found,_=ocr()(scaled(sample,360)[:,:,::-1].copy(),use_det=False,use_cls=False,use_rec=True)
            line,score=found[0][:2] if found else ('',0)
            readable=len(re.findall(r'[一-鿿0-9]',line))>=2
            likely=(readable and score>.40) or (ratio>1.6 and (gray>.42 or near)) or (gray>.65 and near)
            if ratio>2.6 or re.search(r'班|校|学号|电话|[0-9]{3}',line):
                likely=True
        elif kind=='疑似人脸':
            likely=gray>.18 or bw>.16*w
        elif kind=='疑似印章':
            likely=gray>.32
        if likely:
            primary.append((x+bw/2,y+bh/2))
        b.append(bool(likely))
    for b in boxes:
        x,y,bw,bh,_,kind,active=b
        if not active and kind!='疑似人脸':
            b[-1]=any(abs(x+bw/2-cx)<w*.048 and abs(y+bh/2-cy)<h*.09 for cx,cy in primary)
    return sorted(boxes,key=lambda b:not b[-1])


def process(url,enhance):
    image=canvas(url)
    actions=[]
    if enhance and image.getchannel('A').getextrema()[0]==255:
        rgb=np.asarray(image.convert('RGB'))
        fixed=paper(rgb)
        if fixed is not rgb:
            actions.append('保边校正')
        result=light(fixed)
        if result is not fixed:
            actions.append('轻度提亮纸面')
        if actions:
            image=Image.fromarray(result).convert('RGBA')
    boxes=detect(image)
    # Merge repeated detections of a single mark.
    merged=[]
    for x,y,w,h,color,kind in boxes:
        for box in merged:
            l,t,b,d=box[:4]
            area=max(0,min(l+b,x+w)-max(l,x))*max(0,min(t+d,y+h)-max(t,y))
            if area>.58*min(w*h,b*d):
                box[:4]=[min(x,l),min(y,t),max(l+b,x+w)-min(x,l),max(t+d,y+h)-min(y,t)]
                break
        else:
            merged.append([x,y,w,h,color,kind])
    output={'actions':actions,'boxes':rank_regions(image,merged)}
    if actions:
        buf=BytesIO()
        image.save(buf,'PNG',compress_level=1)
        output['image']='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
    return output



def repair(url,regions):
    # The client sends a flattened copy with every private area already covered.
    im=canvas(url)
    a=np.array(im)
    mask=np.zeros(a.shape[:2],np.uint8)
    for x,y,w,h in regions:
        mask[max(0,y):max(0,y+h),max(0,x):max(0,x+w)]=255
    if not mask.any() or (mask>0).mean()>.18:
        raise ValueError('area')
    bgr=a[:,:,:3].copy()
    bgr[mask>0]=0
    # Work at a smaller scale, replacing only the selected pixels.
    small=scaled(bgr,1200)
    m=cv.resize(cv.dilate(mask,np.ones((5,5),np.uint8)),small.shape[1::-1])
    m[m>0]=255
    fixed=cv.resize(cv.inpaint(small,m,5,cv.INPAINT_TELEA),im.size,interpolation=cv.INTER_CUBIC)
    a[mask>0,:3]=fixed[mask>0]
    buf=BytesIO()
    Image.fromarray(a).save(buf,'PNG',compress_level=1)
    return dict(image='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode())
