import numpy as np, sys, json
from PIL import Image
U='/mnt/user-data/uploads/hearth/'
SHEETS={'idle':('5ecc8c08-b0b7-4fa0-af2c-92ecb6c17c84',4),'hurt':('0fb9c861-dba2-4eee-91e9-9c86b3bb3ac8',4),
'attack':('6ab8dc39-c9d5-49bc-afef-cba53511c423',5),'win':('7103fffe-5f4f-4ad7-a5da-bb4a21e0f5b1',4),'lose':('161c7b06-ed22-4270-bc26-e3b9f3f7d393',5)}
def keyed(path,fix_pink=True,thr=140,wid=50):
    im=np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    r,g,b=im[...,0],im[...,1],im[...,2]
    m=np.minimum(r,b)-g
    a=np.clip((thr-m)/wid,0,1)
    B=np.array([255,0,255],np.float32)
    aa=np.maximum(a,1e-3)[...,None]
    c=np.where(a[...,None]<1,(im-(1-a[...,None])*B)/aa,im)
    c=np.clip(c,0,255)
    pink=fix_pink&(c[...,2]>c[...,1]+15)&(c[...,0]>c[...,1]+25)
    c[...,2]=np.where(pink,np.minimum(c[...,2],c[...,1]+6),c[...,2])
    return c.astype(np.uint8),a
def runs(a,N):
    col=(a>0.5).sum(0)>0
    xs=np.where(col)[0]
    for g in range(260,3,-2):
        rs=[];s=xs[0];p=xs[0]
        for x in xs[1:]:
            if x-p>g: rs.append((s,p));s=x
            p=x
        rs.append((s,p))
        if len(rs)==N: return rs,g
    return None,None
if __name__=='__main__':
    for k,(f,N) in SHEETS.items():
        c,a=keyed(U+f+'/'+f+'.jpg')
        rs,g=runs(a,N)
        print(k,a.shape,N,g,rs)
