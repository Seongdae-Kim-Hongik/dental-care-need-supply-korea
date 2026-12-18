source('more.R')
library(Matrix)
MAINFAM='nbinomial';n=229
source(file.path(root,'R1/lib/kh_constraints.R'))
LOG=function(...)print(sprintf(...))
kh_check_panel=function(d,n,vars)stopifnot(nrow(d)==3200,all(is.finite(d$E)),!anyNA(d[,vars]),!anyDuplicated(d[,c('year','area')]),all(d$time==d$year-2010))
DD=DD[order(DD$year,DD$area),]
eval(parse(text=readLines(file.path(root,'R1/lib/88k_struct_kh.R'))[38:45]))
for(ty in strsplit(job,',')[[1]]){
 tag=paste0('KH',ty)
 if(file.exists(paste0(tag,'.done')))next
 safe=function(vars,data,extra,env){
 m=fit(vars,data=data,extra=extra,env=env)
 write.csv(m$summary.fixed,paste0(tag,'.csv'));write.csv(m$summary.hyperpar,paste0(tag,'_hyper.csv'))
 write.csv(data.frame(WAIC=m$waic$waic,DIC=m$dic$dic,n=nrow(data)),paste0(tag,'_fit.csv'))
 file.create(paste0(tag,'.done'));print(c(tag,m$waic$waic))}
 if(ty=='I'){pcp$prec$initial=0;safe(v,DD,ST1,.GlobalEnv)}else kh_fit_repaired(ty,DD,v)
}
