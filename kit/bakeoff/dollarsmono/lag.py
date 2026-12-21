from measure import *
for c,d in takes():
 if c[1]=='2':continue
 feed=list(rows(d/'feed_log.jsonl'));ft=np.array([a['perf_counter']-feed[0]['perf_counter'] for a in feed])
 ref=list(rows(Path('../rtmw3d/out/rtmw3d-x-trt')/c/'poses.jsonl'))
 track={'1':2,'3':3,'4':1}[c[1]]
 def refval(f):
  people=[a for a in ref[f]['people'] if a['track']==track]
  if not people:return [np.nan]*7
  kp=people[0]['kp2d']
  def pt(side,j):
   x,y,score=kp.get(side+'_'+j,[0,0,0])
   return np.array([x,y]) if score>.25 else np.full(2,np.nan)
  hip=np.mean([pt(s,'hip') for s in 'lr'],0)
  return [hip[0]]+[hip[1]-pt(s,j)[1] for j in ['wrist','elbow','ankle'] for s in 'lr']
 src=np.array([refval(a['frame']) for a in feed])
 t,on,q,pos,loc=data(d,3 if c[1]=='3' else 0)
 m=(t> (28 if c[1]=='3' else 3.6))&(on>0)
 t=t[m];loc=loc[m]
 dst=np.column_stack((-loc[:,0,0],loc[:,[28,9,27,8,50,46],2]-loc[:,0:1,2]))
 lags=np.arange(-.4,1.01,.01)
 def scores(ch,mask):
  a=src[np.maximum(0,np.searchsorted(ft,t[mask][None,:]-lags[:,None],side='right')-1)][:,:,ch]
  b=dst[mask][None,:,:]+a*0
  a-=np.nanmean(a,1,keepdims=True);b-=np.nanmean(b,1,keepdims=True)
  return np.nansum(a*b,1)/np.sqrt(np.nansum(a*a,1)*np.nansum(b*b,1))
 print(c,len(t),np.isnan(src).mean(0).round(2))
 for ch in [list(range(7)),[0,2,1,4,3,6,5]]:
  sc=scores(ch,t>0)
  print(ch,'ms',(lags[sc.argmax(0)]*1000).round(),'peak',sc.max(0).round(2))
  for mask in [t>0,*[(t>=i)&(t<i+4) for i in np.arange(t[0],t[-1],4)]]:
   if sum(mask)<32:continue
   z=scores(ch,mask)
   print(round(float(t[mask][0]),2),sum(mask),end=' ')
   for ix in [[1,2,3,4],[5,6],list(range(7))]:
    w=np.nanmean(z[:,ix],1);j=np.nanargmax(w)
    print(int(round(lags[j]*1000)),round(float(w[j]),2),end=' / ')
   print()
