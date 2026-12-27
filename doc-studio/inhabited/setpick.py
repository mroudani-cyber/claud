import json,sys;k=sys.argv[1:];d={i:k[0] for i in('pa','pb','pc','pd','pe','pf')};[d.__setitem__(*q.split('=')) for q in k[1:]];json.dump(d,open('out/pick.json','w'));print(d)
