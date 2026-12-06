# Robustness of the strictly matched adoption comparison (one outcome per decision).
# Folders are set by run_all.sh; the defaults run the simulated data from the repository root.
env <- function(k, v) { x <- Sys.getenv(k); if (nzchar(x)) x else v }
WORK <- env("WORK_DIR", "work/simulated"); OUT <- env("OUT_DIR", "outputs/simulated"); MAT <- env("MAT_DIR", "materials/stimuli")
DATA <- env("DATA_DIR", "data/simulated"); CODE <- env("CODE_DIR", "code")
suppressPackageStartupMessages({library(lme4); library(emmeans)}); emm_options(lmer.df = "asymptotic")
u <- read.csv(file.path(WORK, "dm_dedup.csv"), stringsAsFactors = FALSE); s <- subset(u, matched == 1)
P <- read.csv(file.path(DATA, "participants.csv")); fast <- P$pid[P$duration_s <= quantile(P$duration_s, .05)]
s$nl <- factor(ifelse(s$n_llm == 3, "three", "one"), c("one", "three")); s$ex <- factor(paste0("exp", s$exp))
ctl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
f <- function(lab, x) { m <- glmer(adopt_m ~ nl * ex + (1 | pid) + (1 | pair), x, binomial, control = ctl)
  r <- summary(contrast(emmeans(m, ~ nl, regrid = "response"), "revpairwise"), infer = TRUE)
  cat(sprintf("%-28s n=%5d  %+.3f (%.3f to %.3f) P=%.2g singular=%s\n", lab, nobs(m), r$estimate, r$asymp.LCL, r$asymp.UCL, r$p.value, isSingular(m))) }
f("main", s); f("excluding ambiguous keys", subset(s, ambiguous_key == 0)); f("excluding mathematics", subset(s, subject != "college_mathematics"))
f("excluding fastest 5%", subset(s, !(pid %in% fast)))
