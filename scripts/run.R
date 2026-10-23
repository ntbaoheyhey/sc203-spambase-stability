.libPaths(c(normalizePath('.R-library'),.libPaths()))
source('config.R'); source('R/core.R')
args <- commandArgs(TRUE)
mode <- if(length(args)) args[1] else 'pilot'
stopifnot(mode %in% c('pilot','full','replay'))
config$M <- if(mode=='full') 100L else if(mode=='replay') 1L else 5L
out <- file.path('results',mode); dir.create(out,recursive=TRUE,showWarnings=FALSE)
dat <- load_data()
identity <- list(config=config, data_md5=unname(tools::md5sum('data/spambase.data')),
 code_md5=tools::md5sum(c('R/core.R','config.R')),
 R=R.version.string,packages=vapply(c('glmnet','stabs'),function(p) as.character(packageVersion(p)),''))
manifest <- file.path(out,'manifest.rds')
if(file.exists(manifest)) stopifnot(identical(readRDS(manifest),identity)) else atomic_save(identity,manifest)
writeLines(capture.output(sessionInfo()),file.path(out,'session-info.txt'))
writeLines(capture.output(dput(identity)),file.path(out,'config.txt'))
writeLines(capture.output(formals(getS3method('stabsel','matrix',envir=asNamespace('stabs')))),file.path(out,'stabs-defaults.txt'))
worker <- function(i) {
  path <- file.path(out,sprintf('bootstrap-%03d.rds',i))
  if(file.exists(path)) { cat('Resume: already complete',i,'\n'); return(TRUE) }
  warnings <- character()
  result <- withCallingHandlers(run_bootstrap(i,dat,config),warning=function(w) {
    warnings <<- c(warnings,conditionMessage(w)); invokeRestart('muffleWarning')
  })
  result$warnings <- warnings
  atomic_save(result,path)
  cat(sprintf('%s bootstrap %d/%d: %.1f seconds, %d warnings\n',mode,i,config$M,
              sum(result$seconds),length(warnings))); flush.console()
}

workers <- if(length(args)>1) as.integer(args[2]) else 1L
stopifnot(!is.na(workers),workers>=1L,workers<=8L)
started <- Sys.time()
results <- parallel::mclapply(seq_len(config$M),worker,mc.cores=workers,mc.set.seed=FALSE)
if(any(vapply(results,inherits,logical(1),'try-error'))) stop('A bootstrap failed; inspect log then resume')
timing <- sprintf('Invocation started %s: %.2f seconds; workers=%d',started,as.numeric(difftime(Sys.time(),started,units='secs')),workers)
if(!file.exists(file.path(out,'wall-time.txt'))) writeLines(timing,file.path(out,'wall-time.txt'))
cat(timing,'\n',file=file.path(out,'invocations.log'),append=TRUE)
