root=normalizePath('..')
src=readLines(file.path(root,'R1/lib/81_fit_inla.R'))
Sys.setenv(ST_VER="std3",ST_THREADS="1")
job=commandArgs(TRUE)[1];src[7]='TAG="PERIO"';src[8]='ROOT=root'
src[9]='SHP=file.path(root,"data/boundary/final.shp")'
print(src[7:9])
eval(parse(text=src[c(6,7,8:10,11:21)]))
DD=read.csv('panel.csv');G=st_read(SHP,quiet=T)
g=inla.read.graph(file.path(OUTD,'results_std3/nb_PERIO.graph'))
src[51]=sub('inla\\(form,','inla(form,lincomb=LC,',src[51])
eval(parse(text=src[43:51]))
stopifnot(!anyNA(DD$area),length(unique(DD$area))==229,g$n==229)
h=SETS$S1_narrative_full
v=unique(c(h,FORCED))
stopifnot(length(v)==15)
LC=NULL
run=function(tag,d,vars,ex=character()){
 print(c(tag,nrow(d),length(unique(d$area))))
 if(file.exists(paste0(tag,'.done')))return()
 if(tag=='main')Rprof('profile',event='elapsed')
 m=fitf(vars,'nbinomial',data=d,extra=ex)
 if(tag=='main')Rprof(NULL)
 write.csv(data.frame(WAIC=m$waic$waic,DIC=m$dic$dic,fail=sum(m$cpo$failure),n=nrow(d)),paste0(tag,'_fit.csv'))
 if(tag %in% c('main','W1','W2','W3')){
 u=m$summary.random$area[1:229,]
 write.csv(data.frame(region=G$region,RR=exp(u$mean),prob=sapply(m$marginals.random$area[1:229],function(x)1-inla.pmarginal(0,x))),paste0(tag,'_map.csv'))
 write.csv(data.frame(year=d$year,region=d$fbd_region,y=d$cases,E=d$E,fit=m$summary.fitted.values$mean),paste0(tag,'_pred.csv'))
 }
 write.csv(m$summary.fixed,paste0(tag,'.csv'))
 write.csv(m$summary.hyperpar,paste0(tag,'_hyper.csv'))
 if(!is.null(LC))write.csv(m$summary.lincomb.derived,'post.csv')
 print(c(m$waic$waic,m$dic$dic,sum(m$cpo$failure),m$mode$status))
 file.create(paste0(tag,".done"));print(m$summary.fixed[grep('tert|dentists|income',rownames(m$summary.fixed)),])
}
setwd('results');print(sessionInfo())
if(job=='main'){
run('main',DD,v)
}
if(job=='covid'){
d=DD;ex='post';LC=list()
for(i in h){nm=paste0(i,'_x_post');d[[nm]]=d[[i]]*d$post;ex=c(ex,bt(nm));LC[[i]]=do.call(inla.make.lincomb,setNames(list(1,1),c(i,nm)))[[1]]}
run('covid',d,v,ex)
}

if(job %in% c('W1','W2','W3')){
d=DD[substr(DD$window,1,2)==job,];d$time=d$yiid=d$year-min(d$year)+1
run(job,d,v)}
if(job %in% NEG)run(job,DD,c(v,job))
