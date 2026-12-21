from measure import *
for c,d in takes():
 osc=[];base=[];ll=[];layouts=Counter()
 start=next(rows(d/'feed_log.jsonl'))['perf_counter']
 for a in rows(d/'udp_log.jsonl'):
  u=a['perf_counter']-start
  if c[1]=='3' and u<28 or c[1]=='1' and u<3 or c[1]=='4' and u<0:continue
  if 'osc' in a:
   x=a['osc'];layouts[len(x)]+=1;osc.append(x[1]['args']);base.append(x[0]['args'])
  elif c[1]=='2':
   b=json.loads(a['json_text'])
   if b['present']:ll.append(a['json_text'])
 print(c,layouts,'osc',np.min(osc,0)[:3].round(),np.max(osc,0)[:3].round(),'skeleton',np.ptp(base,axis=0).round(1),'unique',len(set(ll)))
 if c[1]=='2':continue
 allraw=[];all30=[]
 for k in range(5):
  t,on,q,pos,loc=data(d,k)
  ix=np.where((on==1)&(t>(28 if c[1]=='3' else 3)))[0]
  if not ix.size or c[1]=='1' and k==1:continue
  blocks=np.split(ix,np.where((np.diff(t[ix])>.25)|(np.diff(ix)>1))[0]+1)
  print(k,[(round(float(t[j[0]]),2),round(float(t[j[-1]]),2),len(j),round(float((len(j)-1)/np.ptp(t[j])),2)) for j in blocks], 'toe max',np.max(np.linalg.norm(q[ix][:,[47,51],:3],axis=-1)), 'nonroot range',np.ptp(pos[ix,1:],axis=0).max())
  for j in blocks:
   allraw.extend(smooth(unit(q[j])))
   all30.extend(smooth(resample(t[j],unit(q[j]))))
 for a in [allraw,all30]:
  print(len(a),[round(float(np.mean(np.array(a)[:,j])),3) for j in [[7,26],[8,27],[44,48],[45,49],[46,50]]])
