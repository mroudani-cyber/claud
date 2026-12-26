"""one picture for each shot, in the order of the film, and none comes back → picks.json"""
import json
from pathlib import Path
import film as F,plates
A=dict(km='km1IlBAZJH0_',y7='3y7FBN-NuAc_',B3='B3AUMY5IVLo_',Ct='CtpdMkKvB6U_',Wt='Wt1J9FGGqOU_',rW='rWiZqBjyMEA_',WJ='WJw_PtZpnnQ_',Sd='Sd5SQ40sCoI_',LN='LNsxw4VRTgQ_',qv='qvcnEsA2mL8_',G3='G3Yzk-3SZfs_',y9='y9TgiCIw9lQ_',h1='h1t5c2UGWec_',Ko='8Ko3TdPy0TU_',Ws='WsWNWzSwVUA_',Q9='Q934KcLk9gM_',lB='lBauWJX3aAo_',S5='S5d5FMmMo-U_',BA='BAa4u4B2Gjg_',Nc='Nc8a3W5crJg_',e7='e7XVFBCM43Q_')
L='''km2 321 246 B33 Ctd Wt1 449 307 330 410 y72 343 Wt3 301 277 305 y73 290 WJ1 km1 275 229 29 82 39 51 90 356 456 454 54 319 341 372 431 385 278 Ko1 455 qv1 365 G31 360 344 335 km3 339 333 338 317
295 242 qv3 283 300 289 LN2 354 y7d Sd3 373 LN1 326 362 361 311 329 y91 251 WJ3 Ws3 316 h12 4 193 243 294 276 468 279 288 388 Wt2 LNd 397 374 375 292 256 366 146 450 LN3 309 448 302 299 284 254 266
y92 265 363 389 262 186 WJ2 345 402 364 286 332 395 376 334 368 342 297 Q93 403 401 396 331 435 412 391 424 268 400 261 lB1 409 404 Ct3 287 245 282 315 181 274 225 165 202 203 208 260 273 422 S51 BA2
336 293 272 298 Nc3 327 320 318 355 430 Ct1 e71 390 325 469 465 426 446 475 467 460 466 443 Ct2 399 125 445 281'''.split()
def name(x): return f'w{int(x):03d}' if x.isdigit() else A[x[:2]]+dict(d='default').get(x[2:],x[2:])
if __name__=='__main__':
    N=[name(x) for x in L];assert len(set(N))==len(N),[x for x in N if N.count(x)>1]
    P=[q for q in F.scenes()[0] if q['room']=='plate'];assert len(P)==len(N),(len(P),len(N));plates.PICK.write_text(json.dumps({q['plate']['sid']:n for q,n in zip(P,N)},indent=0));print(len(N),'pictures, none twice')
