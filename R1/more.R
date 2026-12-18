source("fit.R")
cache=readRDS('../prior.rds')
stopifnot(identical(cache$graph,g$nbs))
pc$phi=list(prior=cache$x,param=numeric(0))
if(job=='check')run('check',DD,v)
if(job=='income'){
 a=read.csv('../tax.csv',fileEncoding="UTF-8-BOM")
 d=subset(DD,year>=2018)
 ix=match(paste(d$fbd_region,d$year),paste(a$fbd_region,a$year))
 d$avg=a$avg[ix];stopifnot(!anyNA(d$avg),nrow(d)==1603)
 d$time=d$yiid=d$year-2017
 d$income=ave(log(d$avg),d$year,FUN=function(x)as.numeric(scale(x)))
 d$income_raw=ave(d$avg,d$year,FUN=function(x)as.numeric(scale(x)))
 print(cor(d[,c('income','tertiary_educated_share','basic_livelihood_rate')]))
 print(diag(solve(cor(d[,c(v,'income')]))))
 run('subset',d,v);run('tax',d,c(v,'income'));run('raw',d,c(v,'income_raw'))
}
if(job=='edu'){
rv=c('dentists_per_100k','tertiary_educated_share','current_smoking_rate','screening_uptake')
for(tag in c('edu2','edu14')){
 d=DD
 if(tag=='edu2'){d=subset(d,year %in% c(2015,2020));d$time=d$yiid=match(d$year,c(2015,2020))}
 bw=NULL
 for(i in rv){
 z=d[[i]];b=ave(z,d$area);w=z-b-ave(z,d$year)+mean(z)
 d[[paste0(i,'__between')]]=b;d[[paste0(i,'__within')]]=w
 bw=c(bw,paste0(i,c('__between','__within')))}
 run(tag,d,c(setdiff(v,rv),bw))
}}
if(grepl('^mv',job)){
 ix=as.integer(sub('mv','',job))
 sp=read.csv(file.path(OUTD,'results_std3/S7_multiverse_specs.csv'))
 for(i in seq(ix,200,by=7)){
 f=sprintf('mv%03d.csv',i)
 if(file.exists(f))next
 vv=strsplit(sp$vars[i],'|',fixed=T)[[1]]
 m=fitf(c(vv,FORCED),'nbinomial',cpo=FALSE)
 write.csv(m$summary.fixed[vv,],f)
 print(c(i,as.character(Sys.time())))
 }}
if(job=='other'){
 run('noJeju',subset(DD,!grepl('제주',fbd_region)),v)
 run('noSJ',subset(DD,!grepl('세종',fbd_region)),v)
 run('noFour',subset(DD,!grepl('세종|제주|청주시',fbd_region)),v)
 for(outcome in c('GCA','INFECT')){
 a=read.csv(file.path(OUTD,paste0('results_std3/S41_panel_nco_',outcome,'.csv')),fileEncoding='UTF-8-BOM')
 d=DD;ix=match(paste(d$fbd_region,d$year),paste(a$fbd_region,a$year))
 d$cases=a[[paste0('cases_',outcome)]][ix];d$E=a[[paste0('E_',outcome)]][ix];stopifnot(!anyNA(d$cases),!anyNA(d$E))
 run(outcome,d,v)
 }
}
if(job=='kh1')run('KHI',DD,v,ST1)
