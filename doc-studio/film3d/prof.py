import film,time,cProfile,pstats,sys
F=film.Film();t=float(sys.argv[1]);F.frame(t)
p=cProfile.Profile();a=time.time();p.enable()
for i in range(10): F.frame(t+i/24)
p.disable();print('s/frame',(time.time()-a)/10);pstats.Stats(p).sort_stats('tottime').print_stats(9)
