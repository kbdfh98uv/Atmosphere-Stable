"""Deterministic 32-bit BMPs for the optional Atmosphere Stable ES identity."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

FONT = {
    'A':(14,17,17,31,17,17,17),'B':(30,17,17,30,17,17,30),
    'C':(14,17,16,16,16,17,14),'E':(31,16,16,30,16,16,31),
    'F':(31,16,16,30,16,16,16),'H':(17,17,17,31,17,17,17),
    'I':(31,4,4,4,4,4,31),'L':(16,16,16,16,16,16,31),
    'M':(17,27,21,21,17,17,17),'O':(14,17,17,17,17,17,14),
    'P':(30,17,17,30,16,16,16),'R':(30,17,17,30,20,18,17),
    'S':(15,16,16,14,1,1,30),'T':(31,4,4,4,4,4,4),
    'U':(17,17,17,17,17,17,14),'W':(17,17,17,21,21,27,17),
    'Y':(17,17,10,4,4,4,4),' ': (0,0,0,0,0,0,0),
}
BG=(12,19,32,255); WHITE=(240,245,250,255); TEAL=(72,218,192,255)
BLUE=(110,164,255,255); AMBER=(251,191,85,255)

class Canvas:
    def __init__(self,w,h,color=BG):
        self.w,self.h=w,h
        self.p=bytearray(bytes(color)*(w*h))
    def rect(self,x,y,w,h,c):
        if not (0<=x<=x+w<=self.w and 0<=y<=y+h<=self.h):
            raise ValueError('Rectangle outside canvas')
        row=bytes(c)*w
        for j in range(y,y+h):
            start=(j*self.w+x)*4
            self.p[start:start+4*w]=row
    def word(self,s,y,scale,c=WHITE):
        width=(len(s)*6-1)*scale
        x=(self.w-width)//2
        for ch in s:
            for r,bits in enumerate(FONT[ch]):
                for k in range(5):
                    if bits & (1<<(4-k)):
                        self.rect(x+k*scale,y+r*scale,scale,scale,c)
            x+=6*scale
    def mark(self,cx,cy,size,c=TEAL):
        # Three original bars forming a mountain / stylized A.
        for i in range(size):
            dx=i//2
            self.rect(cx-dx-4,cy+i,8,1,c)
            self.rect(cx+dx-4,cy+i,8,1,c)
        self.rect(cx-size//4,cy+size*2//3,size//2,8,c)
    def ccw(self):
        # Hekate's 720x1280 boot framebuffer is rotated counterclockwise.
        out=Canvas(self.h,self.w)
        for y in range(self.h):
            for x in range(self.w):
                a=(y*self.w+x)*4; b=((self.w-1-x)*out.w+y)*4
                out.p[b:b+4]=self.p[a:a+4]
        return out
    def bmp(self):
        data=bytearray(len(self.p)); stride=self.w*4
        for y in range(self.h):
            src=self.p[(self.h-1-y)*stride:(self.h-y)*stride]
            row=bytearray(src); row[0::4],row[2::4]=src[2::4],src[0::4]
            data[y*stride:(y+1)*stride]=row
        return struct.pack('<2sIHHI',b'BM',54+len(data),0,0,54)+struct.pack('<IiiHHIIiiII',40,self.w,self.h,1,32,0,len(data),2835,2835,0,0)+data

def build_assets():
    boot=Canvas(1280,720)
    boot.mark(640,155,120)
    boot.word('ATMOSPHERE',330,14)
    boot.word('STABLE ES',465,9,TEAL)
    boot.rect(520,580,80,4,BLUE);boot.rect(600,580,80,4,TEAL);boot.rect(680,580,80,4,AMBER)
    bg=Canvas(1280,720)
    # Keep all UI regions low contrast and avoid text behind controls.
    for y in range(720):
        bg.rect(0,y,1280,1,(12+y//180,19+y//120,32+y//90,255))
    bg.rect(0,716,1280,4,(28,66,80,255))
    assets={'bootloader/bootlogo.bmp':boot.ccw().bmp(),'bootloader/res/background.bmp':bg.bmp()}
    for name,label,color in [('icon_switch_custom','ES',TEAL),('icon_payload_custom','PAY',BLUE),('stable_emu','EMU',TEAL),('stable_sys','SYS',AMBER),('stable_ofw','OFW',BLUE)]:
        icon=Canvas(192,192)
        icon.rect(12,12,168,4,color);icon.rect(12,176,168,4,color)
        icon.mark(96,30,66,color)
        icon.word(label,119,6)
        assets[f'bootloader/res/{name}.bmp']=icon.bmp()
    return assets

def validate_bmp(data,w,h):
    if len(data)!=54+w*h*4:
        raise ValueError('BMP length')
    magic,size,res1,res2,offset=struct.unpack_from('<2sIHHI',data)
    header,width,height,planes,bpp,compression,imagesize,*_=struct.unpack_from('<IiiHHIIiiII',data,14)
    if (magic,size,res1,res2,offset,header,width,height,planes,bpp,compression,imagesize)!=(b'BM',len(data),0,0,54,40,w,h,1,32,0,w*h*4):
        raise ValueError('BMP header')
    if any(a!=255 for a in data[57::4]):
        raise ValueError('BMP alpha')
    if w*h*4>=4*1024*1024:
        raise ValueError('BMP buffer limit')

def manifest(assets):
    result=[]
    for path,data in sorted(assets.items()):
        w,h=struct.unpack_from('<ii',data,18)
        validate_bmp(data,w,h)
        result.append({'path':path,'width':w,'height':h,'size':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    assets=build_assets()
    print(json.dumps(manifest(assets),indent=2))
    if args.output:
        for path,data in assets.items():
            dst=args.output/path;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
