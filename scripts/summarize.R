source('R/core.R')
args <- commandArgs(TRUE); mode <- if(length(args)) args[1] else 'full'
out <- file.path('results',mode)
manifest <- readRDS(file.path(out,'manifest.rds'))
files <- file.path(out,sprintf('bootstrap-%03d.rds',seq_len(manifest$config$M)))
stopifnot(all(file.exists(files)))
runs <- lapply(files,readRDS)
stopifnot(identical(vapply(runs,`[[`,integer(1),'i'),seq_along(runs)))
ids <- rownames(runs[[1]]$selected)
summary <- do.call(rbind,lapply(seq_along(ids),function(j) {
  z <- do.call(rbind,lapply(runs,function(r) r$selected[j,]))
  stopifnot(nrow(z)==manifest$config$M,ncol(z)==57,all(z %in% 0:1))
  write.csv(z,file.path(out,paste0(ids[j],'-selections.csv')),row.names=FALSE)
  metric <- stability(z,manifest$config$alpha)
  data.frame(method=ids[j],M=nrow(z),as.data.frame(metric),
             mean_features=mean(rowSums(z)),min_features=min(rowSums(z)),
             max_features=max(rowSums(z)),seconds=sum(vapply(runs,function(r) r$seconds[j],0)))
}))
write.csv(summary,file.path(out,'summary.csv'),row.names=FALSE)
write.csv(do.call(rbind,lapply(runs,function(r) data.frame(bootstrap=r$i,method=ids,
 seconds=r$seconds,features=rowSums(r$selected)))),file.path(out,'per-bootstrap.csv'),row.names=FALSE)
writeLines(unlist(lapply(runs,function(r) paste(r$i,r$warnings))),file.path(out,'warnings.txt'))
plot_result <- function() {
  par(mar=c(8,4,3,1))
  ylim <- range(c(0,1,summary$lower,summary$upper),na.rm=TRUE)
  plot(seq_len(7),summary$stability,ylim=ylim,xaxt='n',pch=c(8,rep(16,6)),
       col=c('firebrick',rep('black',6)),xlab='',ylab='Nogueira stability',
       main=paste('Spambase:',manifest$config$M,'outer bootstraps'))
  arrows(1:7,summary$lower,1:7,summary$upper,angle=90,code=3,length=.05)
  axis(1,1:7,ids,las=2,cex.axis=.8); abline(h=0,col='grey80',lty=2)
  mtext('95% asymptotic confidence intervals; logistic LASSO adaptation',side=3,cex=.7)
}
png(file.path(out,'stability.png'),width=1500,height=1000,res=150); plot_result(); dev.off()
svg(file.path(out,'stability.svg'),width=10,height=7); plot_result(); dev.off()
print(summary)

# Approximate visual readings from Figure 12(a), explicitly not raw author data.
reference <- data.frame(method=ids, estimate=c(.50,.84,.73,.76,.81,.79,.79),
                        lower=c(.43,.79,.69,.73,.74,.75,.75),
                        upper=c(.57,.88,.77,.79,.88,.83,.83))
write.csv(reference,file.path(out,'paper-visual-estimates.csv'),row.names=FALSE)
comparison <- function() {
  par(mar=c(8,4,4,1))
  plot(1:7-.09,summary$stability,ylim=range(c(0,1,summary$lower,summary$upper),na.rm=TRUE),
       xlim=c(.5,7.5),xaxt='n',pch=16,col='#006D77',xlab='',ylab='Nogueira stability',
       main='Spambase: implemented experiment vs Figure 12(a)')
  arrows(1:7-.09,summary$lower,1:7-.09,summary$upper,angle=90,code=3,length=.04,col='#006D77')
  points(1:7+.09,reference$estimate,pch=1,col='#C05A00')
  arrows(1:7+.09,reference$lower,1:7+.09,reference$upper,angle=90,code=3,length=.04,col='#C05A00')
  axis(1,1:7,ids,las=2,cex.axis=.8)
  legend('bottomleft',c('This run: logistic adaptation','Paper: approximate readings from figure'),
         pch=c(16,1),col=c('#006D77','#C05A00'),bty='n',cex=.8)
  mtext('Bars: 95% intervals. Paper readings are approximate, not exact reproduction targets.',side=3,cex=.65)
}
png(file.path(out,'comparison.png'),width=1500,height=1000,res=150); comparison(); dev.off()
svg(file.path(out,'comparison.svg'),width=10,height=7); comparison(); dev.off()
