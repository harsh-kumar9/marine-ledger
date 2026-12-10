# Pipe the month counts printed by verify.py --chart into this script.
args <- commandArgs(trailingOnly = TRUE)
counts <- scan(file("stdin"), quiet = TRUE)
stopifnot(length(counts) == 12)
legacy <- numeric(12)
legacy[7] <- sum(counts)
png(args[1], width=1120, height=720, res=132, type="cairo", bg="white")
par(mar=c(3.0, 4.3, 4.2, 1.0), family="sans", col.axis="#344455", las=1)
centres <- barplot(rbind(legacy, counts), beside=TRUE, space=c(0.15, 0.5),
                   col=c("#ae522b", "#006e73"), border=NA, axes=FALSE,
                   names.arg=month.abb, cex.names=0.84, ylim=c(0, 1530))
axis(2, at=seq(0, 1400, 350), lwd=0, lwd.ticks=0)
abline(h=0, col="#76838a", lwd=0.8)
title(main="Where did the July spike come from?", adj=0, line=2.45, cex.main=1.42)
mtext("The same 1,406 museum lots, grouped by the month each archive reports.",
      side=3, line=1.0, adj=0, cex=0.84, col="#344455")
mtext("Museum lots", side=2, line=3.0, las=0, cex=0.85)
text(centres[1,7], legacy[7], "1,406", pos=3, col="#903d20", cex=0.84, font=2)
legend("topright", c("Legacy marine archive", "Makuriwa museum release"),
       fill=c("#ae522b","#006e73"), border=NA, bty="n", cex=0.85)
dev.off()
