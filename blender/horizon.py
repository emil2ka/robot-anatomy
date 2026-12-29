import bpy,numpy as np,os
P=os.path.dirname(os.path.abspath(__file__))+'/../work/'
i=bpy.data.images.load(P+'out/pano/frames/0001.exr'); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(h,w,4)   # строка 0 = надир
el=(np.arange(h)+.5)/h*180-90; ref=a[(el>1.0)&(el<1.8)][...,:3].mean(0); k=400; ref=np.stack([np.convolve(np.r_[ref[-k:,c],ref[:,c],ref[:k,c]],np.ones(2*k+1)/(2*k+1),'valid') for c in range(3)],-1)
for r in np.where((el>-6)&(el<1.6))[0]:
    e=el[r]; g=1 if e>-1.0 else (1-(-1.0-e)/5.0)**1.6; t=ref*(1.0 if e>-1 else (.80+.20*g)); m=np.maximum(a[r,:,:3],t); a[r,:,:3]=a[r,:,:3]*(1-g)+m*g
o=bpy.data.images.new('o',w,h,float_buffer=True); o.pixels.foreach_set(a.ravel()); o.file_format='OPEN_EXR'; s=bpy.context.scene; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='DWAA'; s.view_settings.view_transform='Raw'; o.save_render(P+'pano.exr'); print('HORIZON',a[...,:3].mean(),os.path.getsize(P+'pano.exr')//1024)
