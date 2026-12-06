# Does the effect of three models on final accuracy differ across the four subjects? (likelihood-ratio test, 3 df)
# Folders are set by run_all.sh; the defaults run the simulated data from the repository root.
env <- function(k, v) { x <- Sys.getenv(k); if (nzchar(x)) x else v }
WORK <- env("WORK_DIR", "work/simulated"); OUT <- env("OUT_DIR", "outputs/simulated"); MAT <- env("MAT_DIR", "materials/stimuli")
DATA <- env("DATA_DIR", "data/simulated"); CODE <- env("CODE_DIR", "code")
suppressPackageStartupMessages({library(lme4); library(emmeans)}); emm_options(lmer.df = "asymptotic")
d <- read.csv(file.path(WORK, "d.csv")); d$n_llm_c <- ifelse(d$n_llm == 3, .5, -.5)
d$nl <- factor(ifelse(d$n_llm == 3, "three", "one"), c("one", "three")); d$ex <- factor(paste0("exp", d$exp))
ctl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
m0 <- glmer(final_correct ~ nl * ex + init_correct + subject + (1 | pid) + (1 + n_llm_c | item), d, binomial, control = ctl)
m1 <- glmer(final_correct ~ nl * ex + init_correct + subject * nl + (1 | pid) + (1 + n_llm_c | item), d, binomial, control = ctl)
print(anova(m0, m1)); print(summary(contrast(emmeans(m1, ~ nl | subject, regrid = "response"), "revpairwise"), infer = TRUE))
