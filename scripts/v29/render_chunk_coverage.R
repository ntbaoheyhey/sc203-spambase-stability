# Schematic from recorded K1+ geometry; no audio, model, metric or statistics.
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 1)
draw <- function() {
  par(mar = c(1, 1, 1, 1), family = 'Arial', xaxs = 'i', yaxs = 'i')
  plot.new(); plot.window(xlim = c(-13, 53), ylim = c(0, 11.3))
  ink <- '#172b3b'; blue <- '#21618c'; pale <- '#e8f0f5'; grey <- '#eef0f2'
  text(-12, 10.8, 'Bỏ chunk dư là thay đổi chính sách dừng', adj = 0, cex = 1.45, font = 2, col = ink)
  text(-12, 10.2, 'Sơ đồ input của clip 30 s: cửa sổ 30 s, stride 20 s; không phải waveform.', adj = 0, cex = 0.93, col = '#52616e')
  for (x in c(0, 20, 30, 50)) {
    segments(x, 4.1, x, 9.1, col = '#d9e0e5', lty = 3)
    text(x, 9.35, paste0(x, ' s'), cex = 0.95, col = ink)
  }
  bar <- function(left, right, y, fill, label, border = NA, density = NULL) {
    rect(left, y - 0.31, right, y + 0.31, col = fill, border = border, density = density)
    text((left + right)/2, y, label, cex = 0.9, col = ink)
  }
  text(-12, 8.6, 'Input', adj = 0, font = 2, col = ink)
  bar(0, 30, 8.6, pale, '30 s dữ liệu thật')
  text(-12, 7.4, 'S_off\nVòng lặp', adj = 0, font = 2, col = ink, cex = 0.95)
  bar(0, 30, 7.55, '#bdd6e5', 'Chunk 1: phủ hết input')
  bar(20, 30, 6.65, '#bdd6e5', '10 s thật')
  bar(30, 50, 6.65, grey, '20 s zero padding', border = '#a7b0b7')
  text(35, 5.95, 'Chunk 2 không thêm vùng input mới', adj = 0.5, cex = 0.87, col = '#82502d')
  text(-12, 4.8, 'S_on\nSkipChunk', adj = 0, font = 2, col = ink, cex = 0.95)
  bar(0, 30, 4.8, '#9ecbbd', 'Dừng sau chunk 1')
  segments(-12, 3.7, 52, 3.7, col = '#d9e0e5')
  text(-12, 3.2, 'Input coverage và output support là hai khái niệm riêng', adj = 0, font = 2, col = ink, cex = 1.08)
  text(-12, 2.65, 'K1+: 1.323.000 mẫu input; mỗi chunk decode 1.320.960 mẫu. Common support giữ 1.320.960.', adj = 0, col = ink, cex = 0.88)
  text(-12, 2.15, 'Export pad/trim về chiều dài input không chứng minh phục hồi 2.040 mẫu còn thiếu.', adj = 0, col = ink, cex = 0.88)
  text(-12, 1.65, 'S_fix ghép lại chính các chunk của S_off theo input starts; clock geometry có prior art upstream PR5.', adj = 0, col = ink, cex = 0.88)
  text(-12, 0.95, 'So sánh S_on − S_off đo hệ quả đầy đủ của chính sách đã khóa, gồm model calls, stitching và export.', adj = 0, col = '#52616e', cex = 0.84)
  text(-12, 0.45, 'Sơ đồ không chứng minh chunk dư luôn gây hại hoặc tách riêng tác động của zero padding; cần evidence ghép cặp.', adj = 0, col = '#52616e', cex = 0.84)
}
cairo_pdf(paste0(args[1], '.pdf'), width = 12, height = 6.8, family = 'Arial'); draw(); dev.off()
svg(paste0(args[1], '.svg'), width = 12, height = 6.8, family = 'Arial'); draw(); dev.off()
png(paste0(args[1], '.png'), width = 2400, height = 1360, res = 200, type = 'cairo', family = 'Arial'); draw(); dev.off()
