source('more.R')
RES=getwd();MAINV=v;HYPV=h;MAINFAM='nbinomial';LOG=function(...)print(sprintf(...))
s=readLines(file.path(root,'R1/lib/88g_sens_suite.R'))
eval(parse(text=s[c(28,33:42,55:57)]))
if(job=='ppc'){
 z=readLines(file.path(root,'R1/lib/88h_ppc_varpart.R'))
 eval(parse(text=z[35:length(z)]))

}
if(job=='add'){
 dn=function(an)file.exists(paste0(an,'.csv'))
 summ=function(an,item,m,data,note='',vars=MAINV){
 stopifnot(!is.null(m))
 write.csv(m$summary.fixed,paste0(an,'.csv'));print(c(an,nrow(data),m$waic$waic))}
 eval(parse(text=s[60:69]))
 eval(parse(text=s[76]))
}
