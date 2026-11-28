import json,sys,os
W='/workspace/spanish/ultimate/work/review'
sh=sys.argv[1]; flags=sys.argv[2:]
p=W+'/final_done.json'; d=json.load(open(p)) if os.path.exists(p) else []
ids=json.load(open(f'{W}/final/{sh}.json')); d+= [i for i in ids if i not in d]; json.dump(d,open(p,'w'))
fp=W+'/flagged.txt'; open(fp,'a').write(''.join(f+'\n' for f in flags))
print('reviewed',len(d),'flagged total',len(set(open(fp).read().split())))
