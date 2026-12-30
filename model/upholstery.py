"""Small seamless twill tile. Both the studio and LS25 use the same metre scale."""
from io import BytesIO
from struct import pack_into

TEXTURE='polster_diffuse'
SIZE=512


def uv(x,y,z):
    # One repeat spans four houndstooth motifs on the cloth panels.
    return (x/.136,(y-z)/.136)


def weave():
    import numpy as np
    y,x=np.indices((SIZE,SIZE))
    # Pairs of warp threads pass over and under two weft threads. Changing
    # colour every four threads produces the staggered teeth at the corners.
    warp=(x//16)%8
    weft=(y//16)%8
    top=((warp-weft)%4)<2
    dark=np.where(top,warp<4,weft<4)
    across=np.where(top,x,y)
    grain=.94-.055*np.cos(across*2*np.pi/16)-.04*np.cos(across*2*np.pi/4)
    grain+=np.random.default_rng(1860).normal(0,.049,dark.shape)
    yarn=np.where(dark[...,None],[62,29,19],[219,123,54])
    return np.clip(yarn*grain[...,None],0,255).astype('uint8')


def dds(path):
    from PIL import Image
    image=Image.fromarray(weave())
    blocks=[]
    while True:
        stream=BytesIO()
        image.save(stream,format='DDS',pixel_format='DXT1')
        if not blocks:
            header=bytearray(stream.getvalue()[:128])
        blocks.append(stream.getvalue()[128:])
        if image.width==1:
            break
        image=image.resize((image.width//2,)*2,Image.Resampling.BOX)
    for offset,value in [(8,0xA1007),(20,len(blocks[0])),(28,len(blocks)),(108,0x401008)]:
        pack_into('<I',header,offset,value)
    path.write_bytes(header+b''.join(blocks))
