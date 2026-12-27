"""push_ts.py N START: shares the film from picture START on among N private Kaggle machines, 5-second pieces"""
import json,os,sys,urllib.request as u;from pathlib import Path
U=os.environ['KG_USER'];n,st=int(sys.argv[1]),int(sys.argv[2]);s=(Path(__file__).parent/'kaggle_ts.py').read_text();A=list(range(st,11880,150));NM=('one','two','three','four','five')
for k in range(n):
    b=dict(newTitle='film share '+NM[k],slug=f'{U}/film-share-{NM[k]}',text=s.replace('PIECES=[]',f'PIECES={A[k::n]}'),language='python',kernelType='script',isPrivate=True,enableGpu=False,enableTpu=False,enableInternet=True,datasetDataSources=[U+'/render-pack-two'],competitionDataSources=[],kernelDataSources=[],modelDataSources=[],categoryIds=[])
    j=json.load(u.urlopen(u.Request('https://www.kaggle.com/api/v1/kernels/push',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=60));print(NM[k],j.get('versionNumber'),j.get('error'),j.get('invalidDatasetSources'))
