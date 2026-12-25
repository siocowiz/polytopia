"""Check the two atlas changes and compare the original Oumaji at full resolution."""
import sys,zipfile,UnityPy

def region(z,b,key):
    env=UnityPy.load(z.read('assets/aa/Android/sprites_assets_'+b+'.bundle'))
    atlas=next(o.read() for o in env.objects if o.type.name=='SpriteAtlas')
    s=next(o.read() for o in env.objects if o.type.name=='Sprite' and o.read().m_Name==key)
    e=dict(atlas.m_RenderDataMap)[s.m_RenderDataKey]
    t=e.texture.read()
    r=e.textureRect
    x,y,w,h=map(round,[r.x,r.y,r.width,r.height])
    return t.image.crop((x,t.m_Height-y-h,x+w,t.m_Height-y)).tobytes()

with zipfile.ZipFile(sys.argv[1]) as orig,zipfile.ZipFile(sys.argv[2]) as test:
    assert test.testzip() is None
    changed={n for n in set(orig.namelist())|set(test.namelist()) if not n.startswith('META-INF/') and orig.read(n)!=test.read(n)}
    assert changed=={'assets/aa/Android/sprites_assets_'+b+'.bundle' for b in ('heads','units')}
    for b,suffix in [('heads',''),('units','_Outline')]:
        for name in ['head_oumaji','head_sfinx']:
            same=region(orig,b,name+suffix)==region(test,b,name+suffix)
            print(name+suffix,'unchanged' if same else 'changed')
            assert same==(name=='head_oumaji')
