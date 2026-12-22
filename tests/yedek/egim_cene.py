# Not: çene profilini ve denetim fonksiyonlarını gripper tasarım klasöründeki aci3.py / denetle2.py / cene_profil.json dosyalarından alır;
# o klasörde çalıştırılır: python3 egim_cene.py <taş STL klasörü>
"""Uzun çene eğik inerse: hedef taşa ve komşu taşlara boşluk (mm). Eğim kol düzleminde, pivot taşın tabanı."""
import numpy as np, sys
exec(open('aci3.py',encoding='utf8').read().split("print('1)")[0])
D2=np.arange(0,104,1.0)
def kos_egik(v,cx,cy,s,phi,duzlem):
    # v: taş noktaları (x,y,z) mm, (cx,cy) taş merkezi ofseti gripper çerçevesinde; duzlem 'dz' ya da 'y'
    p=np.radians(phi); P=v.copy(); P[:,0]+=cx; P[:,1]+=cy; h=P[:,2]+1.0
    u = P[:,0] if duzlem=='dz' else P[:,1]
    t = u*np.sin(p) - h*np.cos(p)          # eksen boyunca (aşağı +)
    n = u*np.cos(p) + h*np.sin(p)          # eğim düzleminde eksene dik
    x = X_TAHTA + t
    if duzlem=='dz': dz, y = n, P[:,1]
    else: dz, y = P[:,0], n
    xx=(x[None,:]+D2[:,None]).ravel()
    return bosluk(xx, np.tile(y,len(D2)), np.tile(dz,len(D2)), s)
print('eğim  düzlem   hedef(şah)  hedef(piyon)  komşu en az')
for duz in ('dz','y'):
    for phi in (0,1,2,3,5,10,20,-5,-20):
        hs=kos_egik(TAS['sah'],0,0,S_ACIK,phi,duz); hp=kos_egik(TAS['piyon'],0,0,S_ACIK,phi,duz)
        kb=99
        for k in ('sah','vezir'):
            for i in (-1,0,1):
                for j in (-1,0,1):
                    if i==j==0: continue
                    kb=min(kb,kos_egik(TAS[k],50*i,50*j,S_ACIK,phi,duz))
        print(f'{phi:4d}°  {duz:3}   {hs:8.2f}   {hp:8.2f}   {kb:8.2f}', flush=True)
