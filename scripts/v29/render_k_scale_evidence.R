# Presentation of existing mean/CI fields only; no estimator or bootstrap.
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 2)
d <- read.csv(args[1], stringsAsFactors = FALSE, check.names = FALSE)
items <- unique(d$item)
colours <- c(pq = '#21618c', visqol = '#21618c', runtime = '#82502d', fad = '#82502d')
titles <- c(pq = 'A. PQ tại vùng quyết định', visqol = 'B. ViSQOL tại vùng quyết định',
            runtime = 'C. Runtime toàn pipeline (giây/nguồn)', fad = 'D. FAD whole (khoảng cách cohort)')
directions <- c(pq = 'Dương: điểm dự đoán tăng', visqol = 'Dương: MOS-LQO dự đoán tăng',
                runtime = 'Âm: nhanh hơn', fad = 'Âm: khoảng cách giảm')
regions <- c(tail = 'tail', whole = 'whole', last3 = 'last3', blend_mean = 'blend mean')

draw <- function() {
  par(mfrow = c(2, 2), oma = c(6.3, 0.4, 3.3, 0.4), mar = c(4.2, 7.6, 3.2, 1.1),
      family = 'Arial', las = 1, cex = 0.89, col.axis = '#344352', col.lab = '#344352')
  for (metric in c('pq', 'visqol', 'runtime', 'fad')) {
    r <- d[d$metric == metric, ]
    r <- r[match(items, r$item), ]
    y <- rev(seq_along(items))
    span <- range(c(r$lower, r$upper, 0))
    pad <- max(diff(span) * 0.12, 0.00001)
    limits <- span + c(-pad, pad)
    plot(NA, xlim = limits, ylim = c(0.2, length(items) + 0.7), xlab = 'Delta: candidate - baseline',
         ylab = '', yaxt = 'n', bty = 'n', xaxs = 'i', yaxs = 'i')
    abline(h = y, col = '#e6ebef', lwd = 0.8)
    abline(v = 0, col = '#7f8b96', lty = 2, lwd = 1)
    segments(r$lower, y, r$upper, y, col = colours[[metric]], lwd = 2.5)
    segments(r$lower, y - 0.055, r$lower, y + 0.055, col = colours[[metric]], lwd = 1)
    segments(r$upper, y - 0.055, r$upper, y + 0.055, col = colours[[metric]], lwd = 1)
    points(r$mean, y, pch = 19, cex = 0.9, col = colours[[metric]])
    support <- if (metric == 'runtime') rep('pipeline', nrow(r)) else if (metric == 'fad') rep('whole', nrow(r)) else regions[r$target]
    labels <- paste0(r$item, ' / ', support, '\nn=', r$n, ' / ', r$verdict)
    axis(2, at = y, labels = labels, tick = FALSE, cex.axis = 0.77)
    values <- sprintf('%+.6f [%+.6f; %+.6f]', r$mean, r$lower, r$upper)
    text(limits[1], y - 0.28, labels = values, adj = 0, cex = 0.72, col = '#344352')
    title(main = titles[[metric]], adj = 0, font.main = 2, cex.main = 0.96)
    mtext(directions[[metric]], side = 3, line = 0.2, adj = 0, cex = 0.74, col = '#52616e')
  }
  mtext('SC203: hiệu ứng scale đã kiểm độc lập', side = 3, outer = TRUE, line = 1.35,
        adj = 0.02, cex = 1.25, font = 2, col = '#172b3b')
  mtext('Raw; paired source-bootstrap CI95; 10.000 draws, seed 20261117',
        side = 3, outer = TRUE, line = 0.15, adj = 0.02, cex = 0.85, col = '#52616e')
  notes <- c(
    'Mỗi K dùng cohort và vùng quyết định riêng; không gộp effect hoặc kiểm định giữa các K.',
    'CI pointwise chưa hiệu chuẩn sau pilot continuation hoặc đồng thời nhiều endpoint; WIN theo toàn bộ prereg.',
    'FAD chỉ là một trong năm whole NI gates. NULL không là equivalence. Metric không thay human listening.',
    if (any(!c('K7a', 'K7b') %in% items))
      paste0(paste(c('K7a', 'K7b')[!c('K7a', 'K7b') %in% items], collapse = ', '),
             ' chưa có verdict scale. K7 là proxy ghép variants, không phải nhạc liên tục tự nhiên.') else
      'K7 dùng proxy ghép variants, không phải bài nhạc 90 s liên tục tự nhiên.',
    'K7a runtime gồm chênh I/O: L10 ghi chunks, N10 không ghi; cả hai giữ carry encoding.'
  )
  for (i in seq_along(notes)) mtext(notes[i], side = 1, outer = TRUE, line = i + 0.1,
                                  adj = 0.02, cex = 0.72, col = '#52616e')
}

cairo_pdf(paste0(args[2], '.pdf'), width = 12, height = 8.5, family = 'Arial', onefile = TRUE)
draw(); dev.off()
svg(paste0(args[2], '.svg'), width = 12, height = 8.5, family = 'Arial')
draw(); dev.off()
png(paste0(args[2], '.png'), width = 2400, height = 1700, res = 200, type = 'cairo', family = 'Arial')
draw(); dev.off()
