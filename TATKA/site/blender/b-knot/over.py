# bend the render like the camera's lens did and lay it over the photo
import cv2,numpy as np
exec(open('lib.py').read().split('bg=np')[0])
r=cv2.imread('r_photo.png',-1); g=np.stack(np.meshgrid(np.arange(1400),np.arange(1050)),2).reshape(-1,2).astype(float)
d=(g-[700,525])/f; q=d.copy()
for _ in range(40): q=d/(1+k*(q**2).sum(1,keepdims=True))
m=(q*f+[900,675]).reshape(1050,1400,2).astype(np.float32); w=cv2.remap(r,m[...,0],m[...,1],cv2.INTER_LINEAR); a=w[...,3:]/255.
im8=cv2.imread('D:/PROJ/TATKA/site/wwwroot/img/catalog/beds/1499.jpg'); mask=(w[...,3]>127).astype(np.uint8)
cs,_=cv2.findContours(mask,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); v=cv2.resize(im8,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
cs,_=cv2.findContours((cv2.resize(w[...,3],None,fx=2,fy=2)>127).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(v,cs,-1,(0,255,255),1)
cv2.imwrite('ov_l.png',v[340:1500,220:1450]); cv2.imwrite('ov_r.png',v[340:1500,1350:2600]); cv2.imwrite('ov_b.png',v[1380:2100,250:1650])
cv2.imwrite('side.png',np.vstack([im8[160:800],(w[...,:3]*a+np.array([205,200,200])*(1-a)).astype(np.uint8)[160:800]]))
