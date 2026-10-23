source('R/core.R'); source('vendor/getStability.R')
set.seed(42)
for(m in c(5,20,100)) for(d in c(3,57)) for(prob in c(.1,.5,.9)) {
  z <- matrix(rbinom(m*d,1,prob),m,d)
  actual <- stability(z); reference <- getStability(z)
  if(actual$status=='ok') for(k in names(reference))
    stopifnot(abs(actual[[k]]-reference[[k]]) < 1e-8)
}
z <- matrix(rep(c(1,0,1,0),20),20,4,byrow=TRUE)
stopifnot(stability(z)$stability==1,stability(z)$variance==0)
stopifnot(is.na(stability(matrix(0,10,5))$stability),
          is.na(stability(matrix(1,10,5))$stability))
stopifnot(inherits(try(stability(matrix(.5,10,5)),silent=TRUE),'try-error'))
dat <- load_data(); stopifnot(ncol(dat$x)==57,nrow(dat$x)==4601)
cat('PASS: 18 random matrix comparisons; invariant, degenerate, invalid input and data checks.\n')
