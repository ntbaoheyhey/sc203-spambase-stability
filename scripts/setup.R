dir.create('.R-library',showWarnings=FALSE)
.libPaths(c(normalizePath('.R-library'),.libPaths()))
if(file.exists('package-lock.csv')) {
  lock <- read.csv('package-lock.csv',stringsAsFactors=FALSE)
  dir.create('vendor/packages',recursive=TRUE,showWarnings=FALSE)
  paths <- character()
  for(i in seq_len(nrow(lock))) {
    pkg <- lock$Package[i]; version <- lock$Version[i]
    have <- requireNamespace(pkg,quietly=TRUE) && packageVersion(pkg)==package_version(version)
    if(have) next
    filename <- paste0(pkg,'_',version,'.tar.gz')
    path <- file.path('vendor/packages',filename)
    if(!file.exists(path)) {
      urls <- c(paste0('https://cloud.r-project.org/src/contrib/',filename),
                paste0('https://cloud.r-project.org/src/contrib/Archive/',pkg,'/',filename))
      ok <- FALSE
      for(url in urls) {
        result <- try(download.file(url,path,quiet=TRUE),silent=TRUE)
        if(!inherits(result,'try-error') && result==0) {ok <- TRUE; break}
        unlink(path)
      }
      if(!ok) stop('Cannot download locked dependency: ',filename)
    }
    paths <- c(paths,path)
  }
  if(length(paths)) install.packages(paths,repos=NULL,type='source',lib='.R-library',Ncpus=2)
  for(i in seq_len(nrow(lock))) stopifnot(packageVersion(lock$Package[i])==package_version(lock$Version[i]))
} else {
  install.packages(c('glmnet','stabs'),repos='https://cloud.r-project.org',lib='.R-library',Ncpus=2)
}
writeLines(capture.output(sessionInfo()),'docs/setup-session.txt')
