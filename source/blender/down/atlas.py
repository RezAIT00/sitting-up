"""Shared UV tiles for non-interactive hard finishes, with a guard band for mip maps."""
from pathlib import Path
tiles={
    'enamels':('cream','bone','teal','red','yellow','amber','sage','pine','navy','cast','shadow','ink','wax','terracotta','sponge','crumb'),
    'hardware':('bronze','gold','chrome','iron'),
    'timber':('walnut','honey','ebony','walnut')
}
def bake():
    from PIL import Image
    import numpy as np
    folder=Path(__file__).parent/'tex'
    for tag,arr in tiles.items():
        for side,mode in [('', 'RGB'),('_r','L'),('_n','RGB')]:
            n=4 if len(arr)==16 else 2
            size=2048 if tag=='timber' and side!='_n' else 1024
            cell=size//n
            img=Image.new(mode,(size,size))
            for i,k in enumerate(arr):
                path=folder/(k+side+('.png' if side=='_n' else '.jpg'))
                if not path.exists():src=Image.new('RGB',(cell,cell),(128,128,255))
                else:src=Image.open(path).convert(mode)
                g=cell//32
                small=np.array(src.resize((cell-2*g,cell-2*g),Image.Resampling.LANCZOS))
                pad=((g,g),(g,g))+(((0,0),) if mode=='RGB' else ())
                block=Image.fromarray(np.pad(small,pad,'edge'))
                img.paste(block,(i%n*cell,i//n*cell))
            if side=='_n':img.save(folder/(tag+side+'.png'))
            else:img.save(folder/(tag+side+'.jpg'),quality=94,subsampling=0)
if 'palette' not in globals():bake()
else:
    palette.update({'enamels':('ada589',.34),'hardware':('8c7954',.24,.81),'timber':('6f3f23',.42)})
    # Keep textile translucency on full curtains and leaves. Preserve named game materials.
    tile_lookup={k:(tag,arr.index(k),round(sqrt(len(arr)))) for tag,arr in tiles.items() for k in arr}
    def remap_tile(key,seq):
        tag,index,n=tile_lookup[key]
        a,b=zip(*seq)
        start_u,start_v=min(a),min(b)
        width=max(a)-start_u;height=max(b)-start_v
        m=1/max(1,width,height)
        def fit(x,w):return ((x%1)*max(0,1-w*m)-x*m)
        x0=index%n+.03125+.9375*fit(start_u,width)
        y0=n-1-index//n+.03125+.9375*fit(start_v,height)
        return tag,[((x0+.9375*u*m)/n,(y0+.9375*v*m)/n) for u,v in seq]
