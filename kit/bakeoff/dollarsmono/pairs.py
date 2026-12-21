from measure import *
import cv2,sys
def get(cap,i,w):
 cap.set(1,int(i))
 ok,a=cap.read()
 assert ok
 return cv2.resize(a,(w,round(w*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
def pair(c,d,choices=None):
 src=cv2.VideoCapture('../clips/'+c+'.mp4')
 win=cv2.VideoCapture(str(d/'window.mp4'))
 feed={(r['loop'],r['frame']):r['perf_counter'] for r in rows(d/'feed_log.jsonl')}
 times=np.array([r['perf_counter'] for r in rows(d/'window_log.jsonl')])
 assert win.get(7)==len(times)
 if not choices:choices=[(2,i) for i in range(0,int(src.get(7)),30)]
 thumbs=[]
 for loop,i in choices:
  t=feed[loop,i]
  j=np.argmin(abs(times-t))
  dt=(times[j]-t)*1000
  w=960 if len(choices)==3 else 300
  a,b=get(src,i,w),get(win,j,w)
  if c=='c2_duo':
   b[int(len(b)*.59):,int(w*.68):]=28
   if w==960:cv2.putText(b,'Unrelated preview hidden',(665,440),0,.60,(235,235,235),1,cv2.LINE_AA)
  h=max(len(a),len(b))
  out=np.full((h+36,2*w,3),28,np.uint8)
  out[36:36+len(a),:w]=a
  out[36:36+len(b),w:]=b
  for x,label in [(8,f'{c}  loop {loop}  frame {i}'),(8+w,f'MONO  {j}  {dt:+.0f} ms')]:
   cv2.putText(out,label,(x,25),0,.58,(245,245,245),1,cv2.LINE_AA)
  if len(choices)==3:
   assert cv2.imwrite(str(R/f'stills/dollarsmono_{c}_{i:03}.jpg'),out)
   print(c,loop,i,j,round(dt,1))
  thumbs.append(cv2.resize(out,(520,round(len(out)*260/w))))
 src.release();win.release()
 cv2.imwrite(str(d/'check.jpg'),np.vstack(thumbs))
if __name__=='__main__':
 for c,d in takes():
  if len(sys.argv)==1:pair(c,d)
  elif c==sys.argv[1]:pair(c,d,[tuple(map(int,a.split(','))) for a in sys.argv[2:]])
