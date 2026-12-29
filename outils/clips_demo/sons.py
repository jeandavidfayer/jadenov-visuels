"""4 musiques originales, entièrement synthétisées ici : aucun échantillon, aucune œuvre reprise."""
import numpy as np, wave
SR=48000
f=lambda m:440*2**((m-69)/12)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def piste(path,dur,style,seed):
    S=dict(
     marimba=dict(bpm=112,acc=[[62,66,69],[59,62,66],[67,71,74],[69,73,76]],bas=[38,35,31,33],mel=[0,2,1,2,0,1,2,1]),
     lofi=dict(bpm=82,acc=[[57,60,64,67],[62,65,69,72],[55,59,62,65],[60,64,67,71]],bas=[33,38,31,36],mel=[2,-1,1,-1,3,-1,0,-1]),
     guitare=dict(bpm=100,acc=[[55,59,62],[62,66,69],[64,67,71],[60,64,67]],bas=[31,38,40,36],mel=[0,1,2,1,0,2,1,2]),
     electro=dict(bpm=122,acc=[[65,68,72],[61,65,68],[68,72,75],[63,67,70]],bas=[29,37,32,39],mel=[0,0,2,1,0,2,2,1]))[style]
    r=np.random.default_rng(seed);n=int(SR*dur);o=np.zeros(n+SR*4);b=60/S['bpm'];bar=4*b
    def add(t,s,g):
        i=int(t*SR)
        if i<n:o[i:i+len(s)]+=g*s[:len(o)-i]
    def cordes(m,L):
        p=int(SR/f(m));x=r.uniform(-1,1,p);N=int(L*SR);y=np.zeros(N);buf=x.copy()
        for k in range(0,N,p):
            e=min(p,N-k);y[k:k+e]=buf[:e];buf=.996*.5*(buf+np.roll(buf,1))
        return y
    for B in range(int(dur/bar)+1):
        c=S['acc'][B%4];t0=B*bar;N=int(bar*SR);k=np.arange(N)/SR
        if style in('lofi','electro'):
            nap=sum(np.sin(2*np.pi*f(m)*k+.3*np.sin(2*np.pi*4*k*(style=='lofi')))+.25*np.sin(4*np.pi*f(m)*k) for m in c)
            g=np.minimum(1,k/.15)*np.minimum(1,(bar-k)/.15)
            if style=='electro': g=g*(.35+.65*np.minimum(1,(k%b)/(b*.6)))
            add(t0,nap*g,.05)
        for q in range(4):
            t=t0+q*b;nb=int(b*.9*SR);kb=np.arange(nb)/SR
            if not(style=='lofi' and q in(1,3)): add(t,np.sin(2*np.pi*f(S['bas'][B%4])*kb)*env(nb,.006,.28),.26)
            if style=='electro' or q in(0,2):
                z=np.arange(int(.22*SR))/SR;add(t,np.sin(2*np.pi*np.cumsum(100*np.exp(-z*20)+46)/SR)*np.exp(-z*11),.42)
            if q in(1,3): z=int(.13*SR);add(t,r.standard_normal(z)*np.exp(-np.arange(z)/SR*32),.09)
            for h in((0,.5) if style!='marimba' else(.5,)): z=int(.04*SR);add(t+h*b*(1.12 if style=='lofi' and h else 1),np.diff(r.standard_normal(z),prepend=0)*np.exp(-np.arange(z)/SR*90),.035)
        for e in range(8):
            d=S['mel'][e]
            if d<0: continue
            m=c[d%len(c)]+(12 if style in('marimba','electro') else 0);t=t0+e*b/2;nn=int(.7*SR);z=np.arange(nn)/SR
            if style=='marimba': s=(np.sin(2*np.pi*f(m)*z)+.35*np.sin(2*np.pi*f(m)*4*z)*np.exp(-z*22))*env(nn,.002,.16);g=.2
            elif style=='guitare': s=cordes(m,1.1);g=.2
            elif style=='lofi': s=(np.sin(2*np.pi*f(m)*z)+.5*np.sin(2*np.pi*f(m)*2*z)*np.exp(-z*8))*env(nn,.004,.3);g=.12
            else: s=np.tanh(1.6*(np.sin(2*np.pi*f(m)*z)+.4*np.sin(2*np.pi*f(m)*3*z)))*env(nn,.003,.12);g=.1
            add(t,s,g)
    o=o[:n];a=int(.05*SR);z=int(1.1*SR);o[:a]*=np.linspace(0,1,a);o[-z:]*=np.linspace(1,0,z);o/=np.abs(o).max()*1.12
    st=np.stack([o,np.roll(o,260)],1)
    with wave.open(path,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767*.62).astype('<i2').tobytes())
