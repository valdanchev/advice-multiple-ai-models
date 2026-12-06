# M1: three-vs-one contrast averaged over initial correctness with equal weights and with observed weights.
# Folders are set by run_all.sh; the defaults run the simulated data from the repository root.
env <- function(k, v) { x <- Sys.getenv(k); if (nzchar(x)) x else v }
WORK <- env("WORK_DIR", "work/simulated"); OUT <- env("OUT_DIR", "outputs/simulated"); MAT <- env("MAT_DIR", "materials/stimuli")
DATA <- env("DATA_DIR", "data/simulated"); CODE <- env("CODE_DIR", "code")
suppressPackageStartupMessages({library(lme4); library(emmeans)}); emm_options(lmer.df = "asymptotic")
d <- read.csv(file.path(WORK, "d.csv")); d$n_llm_c <- ifelse(d$n_llm == 3, .5, -.5)
d$nl <- factor(ifelse(d$n_llm == 3, "three", "one"), c("one", "three")); d$ex <- factor(paste0("exp", d$exp)); d$ic <- factor(d$init_correct)
m <- glmer(final_correct ~ nl * ex + ic + (1 | pid) + (1 + n_llm_c | item), d, binomial, control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5)))
e_eq <- emmeans(m, ~ nl, regrid = "response")                                     # equal weights over study and initial correctness
cat("equal weights\n"); print(summary(contrast(e_eq, "revpairwise"), infer = TRUE))
g <- emmeans(m, ~ nl * ex * ic, regrid = "response")
w <- prop.table(table(d$ic)); cat("observed share initially correct:", w[["1"]], "\n")
gr <- summary(g); K <- ifelse(gr$nl == "three", 1, -1) * ifelse(gr$ic == "1", w[["1"]], w[["0"]]) / 2   # equal over study, observed over ic
cat("observed weights over initial correctness\n"); print(summary(contrast(g, list(three_minus_one = K)), infer = TRUE))
for (s in c("exp1", "exp2")) { Ks <- K * 2 * (gr$ex == s); cat(s, "\n"); print(summary(contrast(g, list(three_minus_one = Ks)), infer = TRUE)) }
