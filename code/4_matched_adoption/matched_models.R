# Matched adoption on decision-level outcomes (each distinct wrong option once per decision).
# Folders are set by run_all.sh; the defaults run the simulated data from the repository root.
env <- function(k, v) { x <- Sys.getenv(k); if (nzchar(x)) x else v }
WORK <- env("WORK_DIR", "work/simulated"); OUT <- env("OUT_DIR", "outputs/simulated"); MAT <- env("MAT_DIR", "materials/stimuli")
DATA <- env("DATA_DIR", "data/simulated"); CODE <- env("CODE_DIR", "code")
suppressPackageStartupMessages({library(lme4); library(emmeans)}); emm_options(lmer.df = "asymptotic")
u <- read.csv(file.path(WORK, "dm_dedup.csv"), stringsAsFactors = FALSE)
u$nl <- factor(ifelse(u$n_llm == 3, "three", "one"), c("one", "three")); u$ex <- factor(paste0("exp", u$exp))
u$others_f <- factor(u$others, c("alone", "both correct", "one correct, one different", "one correct, one agrees", "both wrong, none agree", "both wrong, one agrees"))
ctl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
s <- subset(u, matched == 1)
rep <- function(name, m, spec = ~ nl) {
  cat("\n=====", name, " n =", nobs(m), " singular =", isSingular(m), "\n")
  e <- emmeans(m, spec, regrid = "response"); print(summary(e))
  print(summary(contrast(e, "revpairwise"), infer = TRUE))
  print(summary(contrast(emmeans(m, spec), "revpairwise"), infer = TRUE, type = "response")) }
m_s <- glmer(adopt_m ~ nl * ex + (1 | pid) + (1 | pair), s, binomial, control = ctl); rep("M3 strict matched (17 answers), decision level", m_s)
m_d <- glmer(adopt_m ~ nl * ex + (1 | pid) + (1 | pair), u, binomial, control = ctl); rep("M3 all wrong options, decision level", m_d)
m4 <- glmer(adopt_m ~ others_f + ex + (1 | pid) + (1 | pair), u, binomial, control = ctl)
cat("\n===== M4 decision level, n =", nobs(m4), "\n"); e4 <- emmeans(m4, ~ others_f, regrid = "response"); print(summary(e4))
print(summary(contrast(e4, "trt.vs.ctrl", ref = 1), infer = TRUE))
print(summary(contrast(e4, list(agree_minus_diff = c(0, 0, -1, 1, 0, 0), bw_agree_minus_none = c(0, 0, 0, 0, -1, 1))), infer = TRUE))
m4s <- glmer(adopt_m ~ others_f + ex + (1 | pid) + (1 | pair), s, binomial, control = ctl)
cat("\n===== M4 strict matched, n =", nobs(m4s), "\n"); e4s <- emmeans(m4s, ~ others_f, regrid = "response"); print(summary(e4s))
print(summary(contrast(e4s, "trt.vs.ctrl", ref = 1), infer = TRUE))
