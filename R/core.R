# Independent, vectorized implementation of Nogueira et al. (2018).
stability <- function(z, alpha=0.05) {
  stopifnot(is.matrix(z), nrow(z)>1, ncol(z)>0, !anyNA(z), all(z %in% 0:1))
  m <- nrow(z); d <- ncol(z); p <- colMeans(z); k <- rowSums(z)
  a <- mean(p); v <- a*(1-a)
  if(v == 0) return(list(stability=NA_real_, variance=NA_real_, lower=NA_real_,
                         upper=NA_real_, status='degenerate_all_empty_or_full'))
  estimate <- 1 - mean(p*(1-p))*m/(m-1)/v
  influence <- (as.vector(z %*% p)/d - k*a/d -
                  estimate/2*(2*a*k/d-k/d-a+1))/v
  variance <- 4/m^2*sum((influence-mean(influence))^2)
  delta <- qnorm(1-alpha/2)*sqrt(variance)
  list(stability=estimate, variance=variance, lower=estimate-delta,
       upper=estimate+delta, status='ok')
}
load_data <- function() {
  dat <- read.csv('data/spambase.data', header=FALSE)
  lines <- readLines('data/spambase.names')
  names <- sub(':.*', '', grep('^[a-z_][^:]*:', lines, value=TRUE))
  stopifnot(nrow(dat)==4601L, ncol(dat)==58L, length(names)==57L,
            !anyNA(dat), all(is.finite(as.matrix(dat))),
            identical(sort(unique(dat[[58]])), c(0L,1L)))
  x <- as.matrix(dat[,1:57]); colnames(x) <- names
  list(x=x, y=dat[[58]])
}
configurations <- function(d, config) {
  grid <- expand.grid(multiplier=config$multipliers, cutoff=config$cutoffs)
  grid$q <- sqrt(0.8*d)*grid$multiplier
  grid$id <- sprintf('SS_c%.2f_q%.1f', grid$cutoff, grid$multiplier)
  grid
}
# Save via rename so interrupted writes cannot become valid checkpoints.
atomic_save <- function(object, path) {
  tmp <- paste0(path,'.tmp'); saveRDS(object,tmp)
  if(!file.rename(tmp,path)) stop('Cannot commit checkpoint: ',path)
}
run_bootstrap <- function(i, dat, config) {
  # Per-bootstrap independent stream makes scheduling/resume deterministic.
  set.seed(config$seed+i*10000L)
  before <- .Random.seed
  ix <- sample.int(nrow(dat$x), replace=TRUE)
  x <- dat$x[ix,,drop=FALSE]; y <- dat$y[ix]
  # Stratified folds of bootstrap rows; duplicates may cross CV folds as in
  # conventional row-wise bootstrap/CV. This is not held-out performance scoring.
  foldid <- integer(length(y))
  for(label in 0:1) {
    ids <- which(y==label)
    foldid[ids] <- sample(rep(seq_len(config$folds),length.out=length(ids)))
  }
  grid <- configurations(ncol(x),config)
  z <- matrix(0L,7L,ncol(x),dimnames=list(c('LASSO',grid$id),colnames(x)))
  elapsed <- numeric(7); details <- vector('list',7)
  t <- proc.time()[['elapsed']]
  fit <- glmnet::cv.glmnet(x,y,family=config$family,alpha=1,foldid=foldid,
                          type.measure='deviance',standardize=config$standardize,
                          parallel=FALSE)
  z[1,] <- as.integer(as.vector(coef(fit,s='lambda.1se'))[-1] != 0)
  elapsed[1] <- proc.time()[['elapsed']]-t
  details[[1]] <- list(lambda=fit$lambda.1se)
  inner_seeds <- vector('list',6)
  for(j in seq_len(nrow(grid))) {
    inner_seeds[[j]] <- .Random.seed
    t <- proc.time()[['elapsed']]
    ss <- stabs::stabsel(x,y,fitfun=stabs::glmnet.lasso,
      args.fitfun=list(family=config$family,alpha=1,standardize=config$standardize,
                       type='conservative'),
      cutoff=grid$cutoff[j],q=grid$q[j],B=config$B,
      sampling.type=config$sampling.type,assumption=config$assumption,
      papply=lapply,verbose=FALSE)
    z[j+1,ss$selected] <- 1L
    elapsed[j+1] <- proc.time()[['elapsed']]-t
    details[[j+1]] <- list(q=ss$q,cutoff=ss$cutoff,B=ss$B,phat=ss$phat)
  }
  list(i=i,indices=ix,foldid=foldid,rng_before=before,inner_rng=inner_seeds,
       rng_after=.Random.seed,selected=z,seconds=elapsed,details=details)
}
