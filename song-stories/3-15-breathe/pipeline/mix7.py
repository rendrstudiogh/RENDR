import json,subprocess,os,re,numpy as np
from scipy.signal import lfilter
U='/root/.claude/uploads/ba4b1e29-efa7-5fe2-b5c2-d32dc293e898/'
pick=lambda p:U+[f for f in os.listdir(U) if f.startswith(p)][0]
F={'v1':pick('8d0afdef'),'v2':pick('c9890515'),'v3':pick('11267ca0')};SONG=pick('7e9801d1')
SPD=1.05;VP=1.12;sr=48000
S0,DROP,SEND=75.5,128.1,155.2
PRE=(DROP-S0)/SPD;CHD=(152.4-DROP)/SPD;END=(SEND-152.4)/SPD;TOTAL=PRE+CHD+END
L=lambda f,a,b,cap=None:(f,a,b,cap)
# shot key, section, lines [(file,a,b,caption or None=continue)], lead, gap, tail, min
SH=[("'Cold open",'PRE',[L('v1',0,1.67,'3:15 AM.'),L('v1',3.12,3.91,'BOTH *AWAKE*.')],.3,.3,.6,0,1.05),
 ("'Card: 3 weeks",'PRE',[L('v1',5.93,7.16,'3 WEEKS *EARLIER*.')],.12,0,.2,0,1.2),
 ("'Couch: laughing",'PRE',[L('v1',8.45,9.59,'YOU TWO ARE *CLOSE*.'),L('v1',10.12,11.85,'*EVERYONE* SEES IT.')],.15,.12,.15,0,1.32),
 ("'Group chat",'PRE',[L('v1',12.57,14.55,'*EXCEPT* YOU TWO.')],.6,0,.15,0,1.32),
 ("'Call log",'PRE',[L('v1',15.68,16.87,'*HOURS* ON THE PHONE.')],.12,0,.12,1.15,1.35),
 ("'Split: late night calls",'PRE',[L('v1',17.67,18.5,'EVERY *NIGHT*.')],.12,0,.12,1.2,1.35),
 ("'Couch: her head",'PRE',[L('v1',19.86,20.91,"IT'S *NOTHING* THOUGH.")],.15,0,.2,1.3,1.3),
 ("'Chat: inside jokes",'PRE',[L('v1',21.77,23.46,'*JUST* FRIENDS.')],.15,0,.2,1.3,1.3),
 ("'Close-up: smiling",'PRE',[L('v1',24.72,26.27,'YOU *SMILE* AT YOUR PHONE.'),L('v1',27.12,27.81,'A *LOT*.')],.15,.45,.5,0,1.2),
 ("'Her story",'PRE',[L('v2',0,1.65,'THEN *HE* SHOWS UP.')],.6,0,.35,2.2,1.0),
 ("'Close-up: his smile drops",'PRE',[L('v2',2.98,4.07,"YOU DON'T *CARE*.")],.75,0,.6,2.0,.95),
 ("'Chat: did u see",'PRE',[L('v2',5.11,6.1,'YOU SEND "*LOL*".'),L('v2',7.1,8.47)],.2,.3,.45,0,1.05),
 ("'Her: she notices",'PRE',[L('v2',9.72,10.71,'SHE *NOTICES*.')],.6,0,1.2,0,.92),
 ("'Split: phones face down",'PRE',[L('v2',11.87,13.16,"NOW IT'S A *GAME*.")],.3,0,.25,1.6,1.18),
 ("'Split: lock screens",'PRE',[L('v2',14.04,16.66,'WHOEVER TEXTS *FIRST* LOSES.')],.15,0,.2,0,1.22),
 ("'Split: pick it up",'PRE',[L('v2',17.89,19.39,'SO NOBODY *DOES*.')],.25,0,.85,2.0,1.0),
 ("'Split: 3:15, both awake",'PRE',[L('v2',20.42,21.7,'3:15.'),L('v2',22.68,24.16,'*AGAIN*.')],.35,.5,.4,0,.98),
 ("'Split: both type",'PRE',[L('v2',25.29,26.22,'*BOTH* TYPING.'),L('v2',27.08,28.13,'*BOTH* DELETING.')],.3,.45,.6,0,1.12),
 ("'Split: phones down, eyes open",'PRE',[],0,0,0,2.2,1.0),
 ("'Her: morning, she texts first",'CH',[L('v3',0,0.62,'*MORNING*. SHE TEXTS FIRST.'),L('v3',1.75,2.81)],1.0,.25,.3,0,1.05),
 ("'Him: her text lights",'CH',[],0,0,0,2.0,1.0),
 ("'Chat: \"Morning, beautiful",'CH',[L('v3',4.15,6.53,'YOU DELETE "*BEAUTIFUL*".')],.6,0,.2,2.9,1.05),
 ("'Her: shakes her head",'CH',[L('v3',7.58,8.34,'SHE *KNOWS*.')],.8,0,.8,2.4,.95),
 ("'Chat: \"You",'CH',[],0,0,0,2.0,1.0),
 ("'Split: \"You",'CH',[L('v3',9.53,10.37,'YOU *BOTH* DO.'),L('v3',13.0,14.51,'*SAME* TIME TOMORROW.')],.4,1.4,2.0,0,.95)]
def dur(a,b,tp=1):return (b-a+.1)/VP/tp
base=[]
for k,sid,lines,lead,gap,tail,mn,tp in SH:
    d=lead+sum(dur(a,b,tp) for _,a,b,_ in lines)+gap*max(0,len(lines)-1)+tail
    base.append(max(d,mn))
# stretch each section to its music length: extra time goes to tails, weighted to pause beats
PRE=sum(b for b,sh in zip(base,SH) if sh[1]=='PRE');S0=DROP-PRE*SPD;TOTAL=PRE+CHD+END;print('song starts at',round(S0,2))
for sec,target in [('CH',CHD)]:
    idx=[i for i,s in enumerate(SH) if s[1]==sec];have=sum(base[i] for i in idx);extra=target-have
    print(sec,'shots',round(have,2),'music',round(target,2),'extra',round(extra,2))
    w=[ (3 if SH[i][0] in ("'Her: she notices","'Split: phones down, eyes open","'Card: 3 weeks","'Split: phones face down","'Split: \"You","'Him: her text lights","'Chat: \"You") else 1) for i in idx]
    for i,wi in zip(idx,w):base[i]+=extra*wi/sum(w)
t=0;shots=[];place=[];caps=[]
for (k,sid,lines,lead,gap,tail,mn,tp),d in zip(SH,base):
    sec0=0 if sid=='PRE' else PRE
    shots.append((k,sid,round(t-sec0,3),round(t+d-sec0,3)))
    u=t+lead
    for fn,a,b,cap in lines:
        if cap:caps.append([round(u-.06,3),None,cap])
        place.append((fn,a-.04,b+.06,u,tp));u+=dur(a,b,tp);caps[-1][1]=round(u+.45,3);u+=gap
    t+=d
for i in range(len(caps)-1):caps[i][1]=min(caps[i][1],caps[i+1][0]-.02)
print('total video',round(t+END,2))
json.dump({'shots':shots,'caps':caps,'PRE':PRE,'CH':CHD,'END':END},open('t7.json','w'))
# voice
inp=[];fl=[]
for i,(fn,a,b,u,tp) in enumerate(place):
    inp+=['-i',F[fn]];ms=int(u*1000)
    fl.append(f"[{i}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,asetrate={int(44100*VP)},aresample=48000,atempo={tp},afade=t=in:d=0.015,areverse,afade=t=in:d=0.04,areverse,adelay={ms}|{ms}[l{i}]")
fl.append(''.join(f'[l{i}]' for i in range(len(place)))+f"amix=inputs={len(place)}:normalize=0,highpass=f=100,lowpass=f=12000,acompressor=threshold=0.12:ratio=2:attack=15:release=200,loudnorm=I=-16:TP=-2,apad=whole_dur={TOTAL}[vo]")
subprocess.run(['ffmpeg','-loglevel','error','-y',*inp,'-filter_complex',';'.join(fl),'-map','[vo]','-ac','2','-ar','48000','vo7.wav'],check=True)
# song: one continuous run, sped up
raw=subprocess.run(['ffmpeg','-loglevel','error','-i',SONG,'-af',f"atrim={S0}:{SEND},asetpts=PTS-STARTPTS,asetrate={int(44100*SPD)},aresample=48000",'-f','f32le','-ac','2','-'],capture_output=True,check=True).stdout
x=np.frombuffer(raw,dtype=np.float32).reshape(-1,2).astype(np.float64);n=len(x)
def lp(fc):
    w=2*np.pi*fc/sr;al=np.sin(w)/(2*.707);c=np.cos(w);b=np.array([(1-c)/2,1-c,(1-c)/2]);a=np.array([1+al,-2*c,1-al]);return b/a[0],a/a[0]
b,a=lp(650);filt=lfilter(b,a,lfilter(b,a,x,axis=0),axis=0)   # 24 dB/oct, steady
dropS=int(PRE*sr);xf=int(.06*sr)
y=x.copy()*10**(-11.5/20)                     # chorus: full, unfiltered
y[:dropS]=filt[:dropS]*10**(-16/20)        # before the drop: muffled, underneath, one level
r=np.linspace(0,1,xf)[:,None];y[dropS:dropS+xf]=filt[dropS:dropS+xf]*10**(-16/20)*(1-r)+x[dropS:dropS+xf]*10**(-11.5/20)*r
fi=int(1.2*sr);y[:fi]*=np.linspace(0,1,fi)[:,None]
fo=int((TOTAL-2.4)*sr);y[fo:]*=np.linspace(1,0,n-fo)[:,None]
y.astype(np.float32).tofile('song7.f32')
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar','48000','-ac','2','-i','song7.f32','-i','vo7.wav','-filter_complex',
 f"[0:a][1:a]amix=inputs=2:normalize=0,alimiter=limit=0.89,atrim=0:{TOTAL}[m]",'-map','[m]','-ar','48000','mix7.wav'],check=True)
# levels
def R(f,a,b):
    d=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-af',f'atrim={a}:{b}','-ac','1','-f','f32le','-'],capture_output=True).stdout
    z=np.frombuffer(d,dtype=np.float32);return round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1)
print('song before drop',R('song4.wav' if False else 'mix7.wav',0,0) if False else '', 'voice avg',R('vo7.wav',0,TOTAL))
z=y[:,0];print('song pre',round(20*np.log10(np.sqrt((z[:dropS]**2).mean())),1),'song chorus',round(20*np.log10(np.sqrt((z[dropS:fo]**2).mean())),1))
