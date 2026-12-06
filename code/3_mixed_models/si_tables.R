# Full fixed- and random-effects tables of the mixed models (SI Appendix, S5). M3 and M4 use one outcome per decision and
# distinct wrong answer (dm_dedup.csv, from matched_prep.py); M7 uses one outcome per model.
# Folders are set by run_all.sh; the defaults run the simulated data from the repository root.
env <- function(k, v) { x <- Sys.getenv(k); if (nzchar(x)) x else v }
WORK <- env("WORK_DIR", "work/simulated"); OUT <- env("OUT_DIR", "outputs/simulated"); MAT <- env("MAT_DIR", "materials/stimuli")
DATA <- env("DATA_DIR", "data/simulated"); CODE <- env("CODE_DIR", "code")
suppressPackageStartupMessages({library(lme4); library(jsonlite)})
d  <- read.csv(file.path(WORK, "d.csv"),  stringsAsFactors = FALSE, colClasses = c(item = "character"))
dm <- read.csv(file.path(WORK, "dm.csv"), stringsAsFactors = FALSE, colClasses = c(item = "character"))
ctl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
code <- function(x) { x$n_llm_c <- ifelse(x$n_llm == 3, .5, -.5)
  x$nl <- factor(ifelse(x$n_llm == 3, "three", "one"), c("one", "three")); x$ex <- factor(paste0("exp", x$exp)); x }
d <- code(d); dm <- code(dm)
dm$others_f <- factor(dm$others, c("alone", "both correct", "one correct, one different", "one correct, one agrees", "both wrong, none agree", "both wrong, one agrees"))
dm$gpt <- factor(ifelse(dm$model_m == "GPT-4o", "GPT-4o", "other"))
u <- read.csv(file.path(WORK, "dm_dedup.csv"), stringsAsFactors = FALSE, colClasses = c(item = "character")); u <- code(u)
u$others_f <- factor(u$others, c("alone", "both correct", "one correct, one different", "one correct, one agrees", "both wrong, none agree", "both wrong, one agrees"))
M <- list(
  M1 = list(final_correct ~ nl * ex + init_correct + (1 | pid) + (1 + n_llm_c | item), d),
  M2h = list(harm ~ nl * ex + (1 | pid) + (1 | item), subset(d, init_correct == 1)),
  M2b = list(benefit ~ nl * ex + (1 | pid) + (1 | item), subset(d, init_correct == 0)),
  M3 = list(adopt_m ~ nl * ex + (1 | pid) + (1 | pair), subset(u, matched == 1)),
  M3all = list(adopt_m ~ nl * ex + (1 | pid) + (1 | pair), u),
  M4 = list(adopt_m ~ others_f + ex + (1 | pid) + (1 | pair), u),
  M5 = list(follow_wrong ~ nl * ex + (1 | pid) + (1 | item), subset(d, opp_wrong == 1)),
  M7 = list(adopt_m ~ gpt * nl + ex + (1 | pid) + (1 | item:model_m), dm))
out <- list()
M <- M[c("M1", "M2h", "M2b", "M3", "M3all", "M4", "M5", "M7")]
for (k in names(M)) {
  m <- glmer(M[[k]][[1]], data = M[[k]][[2]], family = binomial, control = ctl)
  co <- summary(m)$coefficients; vc <- as.data.frame(VarCorr(m))
  out[[k]] <- list(formula = deparse1(M[[k]][[1]]), nobs = nobs(m), ngrps = as.list(ngrps(m)), singular = isSingular(m),
    fixed = data.frame(term = rownames(co), est = co[, 1], se = co[, 2], z = co[, 3], p = co[, 4], row.names = NULL),
    random = vc[, c("grp", "var1", "var2", "sdcor")], aic = AIC(m))
  cat("\n=====", k, deparse1(M[[k]][[1]]), " n =", nobs(m), "\n"); print(round(co, 4)); print(vc[, c("grp", "var1", "var2", "sdcor")]); print(ngrps(m))
}
write_json(out, file.path(OUT, "si_tables.json"), digits = 8, auto_unbox = TRUE, pretty = TRUE)
m4a <- glmer(adopt_m ~ others_f + ex + (1 | pid) + (1 | pair), subset(u, ambiguous_key == 0), binomial, control = ctl)
suppressPackageStartupMessages(library(emmeans)); cat("\n== M4 excluding ambiguous keys\n"); print(summary(emmeans(m4a, ~ others_f, regrid = "response")))
m3a <- glmer(adopt_m ~ nl * ex + (1 | pid) + (1 | pair), subset(u, matched == 1 & ambiguous_key == 0), binomial, control = ctl)
cat("\n== M3 strict OR\n"); m3 <- glmer(adopt_m ~ nl * ex + (1 | pid) + (1 | pair), subset(u, matched == 1), binomial, control = ctl)
print(summary(contrast(emmeans(m3, ~ nl), "revpairwise"), infer = TRUE, type = "response"), digits = 6)
