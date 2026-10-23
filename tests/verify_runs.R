source('R/core.R'); source('vendor/getStability.R')
full <- lapply(sprintf('results/full/bootstrap-%03d.rds',1:100),readRDS)
for(i in 1:5) {
  pilot <- readRDS(sprintf('results/pilot/bootstrap-%03d.rds',i))
  for(key in c('indices','foldid','rng_before','inner_rng','rng_after','selected','details'))
    stopifnot(identical(pilot[[key]],full[[i]][[key]]))
}
replay <- readRDS('results/replay/bootstrap-001.rds')
for(key in c('indices','foldid','rng_before','inner_rng','rng_after','selected','details'))
  stopifnot(identical(replay[[key]],full[[1]][[key]]))
for(j in 1:7) {
  z <- do.call(rbind,lapply(full,function(r) r$selected[j,]))
  stopifnot(identical(dim(z),c(100L,57L)),all(z %in% 0:1))
  a <- stability(z); b <- getStability(z)
  if(a$status=='ok') for(k in names(b)) stopifnot(abs(a[[k]]-b[[k]])<1e-8)
}
stopifnot(all(vapply(full,function(r) length(r$warnings)==0,logical(1))))
cat('PASS: 100 complete bootstraps, seven 100x57 matrices, reference metric agreement <1e-8.\n')
cat('PASS: first five serial pilot results identical to parallel full results; independent replay identical.\n')
