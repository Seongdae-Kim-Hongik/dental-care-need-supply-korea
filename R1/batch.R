source('more.R')
MAINV=v;HYPV=h;MAINFAM='nbinomial';RES=getwd()
s=readLines(file.path(root,'R1/lib/88g_sens_suite.R'))
eval(parse(text=s[c(28,33:42,55:57)]))
set.seed(261218)
LOG=function(...)print(sprintf(...))
dn=function(an)file.exists(paste0(an,'.csv'))
summ=function(an,item,m,data,note='',vars=MAINV){
 stopifnot(!is.null(m));write.csv(m$summary.fixed,paste0(an,'.csv'))
 write.csv(data.frame(n=nrow(data),WAIC=m$waic$waic),paste0(an,'_fit.csv'))
 print(c(an,nrow(data),m$waic$waic))}
if(job=='prior'){
 pp=INLA:::inla.pc.bym.phi(graph=g,u=.5,alpha=.5,scale.model=T,return.as.table=T,adjust.for.con.comp=1)
 for(j in 1:3){pc$phi$prior=pp;pc$prec$param=list(c(.5,.01),c(1,.01),c(2,.05))[[j]]
 run(paste0('prior',j),DD,v)}
}
if(job=='oos'){
 eval(parse(text=s[77:82]))
}
if(job=='sp'){
 for(j in c("f(area,model='besag',graph=g,scale.model=TRUE,constr=TRUE,hyper=pcp)","f(area,model='iid',hyper=pcp)","")){
 tag=if(j=='')'none' else if(grepl('besag',j))'icar' else 'iid'
 if(!dn(tag))summ(tag,'',fitX(v,DD,sp=j),DD)
 }
}
if(job=='age'){
 run('omit80',DD,setdiff(v,'pop80_share'))
 q=read.csv(file.path(OUTD,'panel_PERIO_s8.csv'),fileEncoding='UTF-8-BOM')
 z=DD;z$E=q$E[match(paste(z$year,z$key),paste(q$year,q$key))];stopifnot(!anyNA(z$E))
 run('age8',z,v)
 z=DD;ix=z$fbd_region=='제주도제주시'&z$year==2011;stopifnot(sum(ix)==1)
 z$dentists_per_100k_raw[ix]=log(149e5/z$population[ix])
 z$dentists_per_100k=as.numeric(scale(z$dentists_per_100k_raw))*sqrt(nrow(z)/(nrow(z)-1))
 run('jeju149',z,v)
 GROUP=5;eval(parse(text=s[86]))
}
if(job %in% c('knn3','knn4','knn5','queen')){
 gf=if(job=='queen')file.path(OUTD,'results_s577/nb_PERIO.graph') else file.path(OUTD,paste0('results_std3/S20_nb_',job,'.graph'))
 g=inla.read.graph(gf)
 pc$phi=list(prior='pc',param=c(.5,2/3))
 run(job,DD,v)
}
if(grepl('^skip',job)){
 block=as.integer(sub('skip','',job))
 for(i in seq(block,51,by=7)){
  if(i<=17){u=sort(unique(DD$sido))[i];z=DD[DD$sido!=u,];tag=paste0('province',u)}
  if(i>17 && i<=31){y=2011+i-18;z=reidx(DD[DD$year!=y,]);tag=paste0('year',y)}
  if(i>31){
   tag=paste0('noise',i-31)
   X=rdp(sprintf('perturb%02d.csv',i-31));z=mrg(DD,X,MAINV)}
  if(!dn(tag))summ(tag,'',fitX(MAINV,z),z)
 }
}
if(job=='matched'){
 for(l in 1:2){
 X=rdp(sprintf('S41_panel_lag%d.csv',l));Z=mrg(DD,X,HYPV)
 z=reidx(DD[complete.cases(Z[,HYPV]),]);stopifnot(nrow(z)==3200-229*l)
 summ(paste0('matched',l),'',fitX(MAINV,z),z)
 }}
