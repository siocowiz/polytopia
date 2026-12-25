"""Pack the original Salakot art into a private local copy of the Android build."""
import sys,struct,hashlib,zipfile,re
from pathlib import Path
import UnityPy,etcpak
from PIL import Image,ImageDraw,ImageFilter
from UnityPy.streams import EndianBinaryReader

def mesh(mask, sprite, data):
    rd=sprite.m_RD
    vd=rd.m_VertexData
    transform=data.uvTransform
    pts=[(round(x*transform.x+transform.y), round(y*transform.z+transform.w))
         for x,y,z in struct.iter_unpack('<fff',bytes(vd.m_DataSize[:12*vd.m_VertexCount]))]
    pen=ImageDraw.Draw(mask)
    for tri in struct.iter_unpack('<HHH',bytes(rd.m_IndexBuffer)):
        pen.polygon([pts[i] for i in tri],fill=255)

def replace(buf, key):
    env=UnityPy.load(buf)
    bundle=next(iter(env.files.values()))
    atlas=next(o.read() for o in env.objects if o.type.name=='SpriteAtlas')
    entries=dict(atlas.m_RenderDataMap)
    sprites=[o.read() for o in env.objects if o.type.name=='Sprite']
    s=next(s for s in sprites if s.m_Name==key)
    data=entries[s.m_RenderDataKey]
    t=data.texture.read()
    assert t.m_TextureFormat==47 and t.m_StreamData.offset==0
    size=(t.m_Width,t.m_Height)
    mine=Image.new('L',size)
    others=Image.new('L',size)
    for other in sprites:
        entry=entries[other.m_RenderDataKey]
        if entry.texture.path_id==data.texture.path_id:
            mesh(mine if other is s else others,other,entry)
    r=data.textureRect
    outline=key.endswith('Outline')
    art=Image.open(Path(__file__).with_name('salakot.png')).convert('RGBA')
    art=art.crop((122,99,1134,1185)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    art=art.resize((37,42) if outline else (259,292),Image.Resampling.LANCZOS)
    if outline:
        silhouette=art.getchannel('A').filter(ImageFilter.MaxFilter(3))
        art=Image.new('RGBA',art.size,'white')
        art.putalpha(silhouette)
    base=Image.new('RGBA',size)
    base.paste(art,(round(r.x+(r.width-art.width)/2),round(r.y+(r.height-art.height)/2)))
    resource=t.m_StreamData.path.split('/')[-1]
    original=bytes(bundle.files[resource].bytes)
    out=bytearray(original)
    offset=0
    for level in range(4 if outline else 6):
        ratio=2**level
        w,h=(n//ratio for n in size)
        tile=ratio*4
        x0,y0,x1,y1=mine.getbbox()
        limits=(x0//tile*tile,y0//tile*tile,(x1+tile-1)//tile*tile,(y1+tile-1)//tile*tile)
        patch=base.crop(limits)
        if level: patch=patch.resize((patch.width//ratio,patch.height//ratio),Image.Resampling.LANCZOS)
        encoded=etcpak.compress_etc2_rgba(patch.tobytes(),patch.width,patch.height)
        count=0
        for y in range(limits[1],limits[3],tile):
            for x in range(limits[0],limits[2],tile):
                region=(x,y,x+tile,y+tile)
                if not mine.crop(region).getbbox() or others.crop(region).getbbox(): continue
                i=offset+16*((y//tile)*(w//4)+x//tile)
                j=16*(((y-limits[1])//tile)*(patch.width//4)+(x-limits[0])//tile)
                out[i:i+16]=encoded[j:j+16]
                count+=1
        print(key,'mip',level,'blocks',count)
        offset+=w*h
    assert len(out)==len(original) and out!=original
    block=EndianBinaryReader(bytes(out))
    block.flags=bundle.files[resource].flags
    bundle.files[resource]=block
    packed=bundle.save(packer='lz4')
    check=next(iter(UnityPy.load(packed).files.values()))
    assert bytes(check.files[resource].bytes)==out
    return packed

def main(source, destination):
    if hashlib.sha256(source.read_bytes()).hexdigest()!='d5c1508dbaba0975ac4279165169d4d33ec16308ed18af3677d241214f154628':
        raise ValueError('Unsupported APK build. No output written.')
    targets={'assets/aa/Android/sprites_assets_heads.bundle':'head_sfinx',
             'assets/aa/Android/sprites_assets_units.bundle':'head_sfinx_Outline'}
    with zipfile.ZipFile(source) as src:
        changes={name:replace(src.read(name),key) for name,key in targets.items()}
        with zipfile.ZipFile(destination,'x') as dst:
            for info in src.infolist():
                name=info.filename
                if re.match(r'META-INF/(MANIFEST.MF|[^/]+\.(SF|RSA|DSA|EC))$',name,re.I): continue
                content=changes[name] if name in changes else src.read(info)
                info.extra=b''
                dst.writestr(info,content)
    print('Created unsigned local test copy',destination)

if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
