#!/usr/bin/env python3
"""2 つの ext4 イメージを比べ、内容・権限・SELinux ラベルが違うファイルを表示する。
使い方: verify-image.py 元.img 新.img 作業ディレクトリ (数 GB の空きが必要)"""
import subprocess,sys,re,os,hashlib,shutil
A,B,T=sys.argv[1:4]
os.makedirs(T,exist_ok=True)
def dbg(img,cmds):
    f=T+'/v.cmd'; open(f,'w').write('\n'.join(cmds)+'\n')
    return subprocess.run(['/usr/sbin/debugfs','-f',f,img],capture_output=True).stdout.decode('utf8','replace')
def tree(img,d):
    shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    subprocess.run(['/usr/sbin/debugfs','-R',f'rdump / {d}',img],capture_output=True)
    r={}
    for p,ds,fs in os.walk(d):
        for n in ds+fs:
            q=os.path.join(p,n); k=q[len(d):]
            r[k]=('L',os.readlink(q)) if os.path.islink(q) else ('D','') if os.path.isdir(q) else ('F',hashlib.sha256(open(q,'rb').read()).hexdigest())
    return r
def meta(img,paths):
    out=dbg(img,[x for p in paths for x in (f'stat "{p}"',f'ea_list "{p}"')])
    r={}
    for blk in out.split('debugfs: stat ')[1:]:
        p=blk.split('\n',1)[0].strip('" ')
        g=lambda x:(re.search(x,blk) or [None,None])[1]
        r[p]=(g(r'Type: (\S+)'),g(r'Mode:\s+(\S+)'),g(r'User:\s+(\d+)'),g(r'Group:\s+(\d+)'),tuple(sorted(set(re.findall(r'^\s+((?:security|user|trusted)\.\S+ \(\d+\).*)$',blk,re.M)))))
    return r
a,b=tree(A,T+'/ta'),tree(B,T+'/tb')
print('files',len(a),len(b),'added',sorted(b.keys()-a.keys())[:5],'removed',sorted(a.keys()-b.keys())[:5])
ch=sorted(k for k in a if a[k]!=b.get(k)); ko=[k for k in ch if k.startswith('/lib/modules/') and k.endswith('.ko')]
print('content changed',len(ch),'of which modules',len(ko),'other',[k for k in ch if k not in ko])
ma,mb=meta(A,sorted(a)),meta(B,sorted(a)); print('meta read',len(ma),len(mb),'labelled',sum('selinux' in str(v[4]) for v in ma.values()))
print('meta changed',[ (k,ma[k],mb.get(k)) for k in ma if ma[k]!=mb.get(k)][:5])
print('changed',ch)
