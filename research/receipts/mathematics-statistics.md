# Receipt: mathematics / statistics

Current rerunnable scripts are under the dated rework headings at the end. The original scripts and outputs below remain as the first-attempt record.

The recorded values in Examples 1 to 3, the introduction, Tables 1 to 5 and Appendix Table A.1 of a classic study of binomial confidence intervals, recomputed using finite probability sums and numerical quantiles. “Exact coverage” here distinguishes direct probability calculation from simulation, not floating-point arithmetic from exact arithmetic.

## Published value

L. D. Brown, T. T. Cai and A. DasGupta, "Interval Estimation for a Binomial Proportion", Statistical Science 16(2), 101-133, 2001, https://doi.org/10.1214/ss/1009213286 . Repository record: https://repository.upenn.edu/handle/20.500.14332/47517 . Anchor values: C(0.2, 30) = 0.946 and C(0.2, 98) = 0.928.

## Pass criterion, fixed before the first run

Every value in Examples 1-3, Tables 1-5 and Appendix Table A.1 agrees with exact recomputation to within 0.001 (one unit in the last printed place). Any value that does not is listed, and counts as a discrepancy only after a second, independent computation.

## Verdict

**Partial: 1,055 of 1,057 values agree within 0.001; the criterion that every value agree is missed by two.** 1,020 round to the printed three decimals. The anchor values compute to 0.946328 and 0.928100, which round to the printed 0.946 and 0.928. A second independent computation gives the same results as R for the two values below, to the digits R reports; these differ from the printed values.

| Where | Printed | Computed in R | Second computation (Arb, 200 bits) |
| --- | --- | --- | --- |
| Introduction, C(0.5, 17) | 0.953 | 0.95095825 | 0.950958251953 (Table 1 of the paper prints 0.951) |
| Table 3, gamma = 5 | 0.875 | 0.86989489 | 0.869894888604 |

For the Table 3 entry, the same Poisson sum without its upper limit is 0.875348, close to the printed value; that is an observation, not an established cause. Direct coverage at p = 5/n approaches 0.86989 as n grows. The remaining values that miss the third decimal are all in Tables 5 and A.1 and differ by at most 0.00055; rounding twice would explain this, but that is not established.

Reviewer source check, 2026-12-04: opened the repository PDF at https://repository.upenn.edu/server/api/core/bitstreams/c3690c8b-efaf-485b-a984-39cfc22aae13/content . Example 1, p. 104 prints C(0.2, 30) = 0.946 and C(0.2, 98) = 0.928; p. 102 prints 0.953 at n = 17, Table 1 on p. 104 prints 0.951, and Table 3 on p. 106 prints 0.875 at gamma = 5. Searches for `"Brown" "Cai" "DasGupta" "Interval Estimation for a Binomial Proportion" erratum correction` and `"1009213286" correction erratum` found no published erratum. The publisher DOI resolves but its content was blocked by a security check. No published correction was established, so neither difference is called an error in the paper.

## Environment

Darwin 25.2.0 arm64, Apple M1 Pro. uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin); Python 3.12.15. R 4.3.2 was already installed; its installation is not in the timings. The first light uses base R only. The paper is downloaded during the run step.

Resolved packages:

```
fonttools==4.69.1
pypdf==7.2.0
python-flint==0.9.0
```

## Wall clock

Cold arrival on 2026-12-04: a new empty folder, an empty uv cache and a Python downloaded by uv.

| Step | Seconds |
| --- | --- |
| Install (`uv sync --script first_light.py`) | 6 |
| Run (`uv run first_light.py`) | 60 |
| Total | 66 |

The machine was shared with other jobs: load averages 29.40 43.17 41.98 before and 21.61 37.98 40.12 after, on 10 cores. The run step includes macOS scanning newly installed binaries on first use.

Timing provenance recovered, 2026-12-04: `cold/statistics-013131/work/timing.txt` records 6 seconds for `uv sync --script first_light.py` and 60 seconds for `uv run first_light.py`; that same folder's `run.log` contains the displayed 10.2-second internal timer. The page's 2 minutes is the 66-second sum rounded up. The wrapper measures complete commands; the script's timer starts after imports, so it covers a shorter interval. The figure covers managed-Python/environment setup and the first-result command from a new folder, not plotting or later bench probes. R 4.3.2 was already installed; neither R installation nor the optional R-package bench is included.

Rework closed the unpinned current fonttools metadata, explicit R binary installation and misleading current-script comments; the dated sections below retain commands, scripts and outputs. The original scripts remain historical evidence. The original system installation of framework R 4.3.2 is still unknown; the separately tested no-administrator base-R 4.6.2 method is recorded.

## How to run

From an empty `work/first-light/`, save the files below under the names given, then:

```sh
uv run first_light.py
uv run plot.py fig1.csv bcd_values.csv mathematics-statistics.png
```

## Script: `first_light.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["pypdf==7.2.0", "fonttools", "python-flint==0.9.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Fetch Brown, Cai & DasGupta (2001), recompute its printed numbers in R, then recompute any
large mismatch a second way in 200-bit ball arithmetic.

Needs uv, curl and R (base R only). Keep bcd.R beside this file. usage: uv run first_light.py
"""
import hashlib, logging, subprocess, time
import pypdf
from flint import arb, fmpz, ctx

T0 = time.time()
URL = "https://repository.upenn.edu/server/api/core/bitstreams/c3690c8b-efaf-485b-a984-39cfc22aae13/content"
subprocess.run(["curl", "-sSL", "--fail", "-m", "180", "-o", "bcd.pdf", URL], check=True)
print("paper sha256", hashlib.sha256(open("bcd.pdf", "rb").read()).hexdigest())
logging.getLogger("pypdf").setLevel(logging.ERROR)
reader = pypdf.PdfReader("bcd.pdf")
open("bcd.txt", "w").write("\n".join(p.extract_text(extraction_mode="layout") for p in reader.pages))
print(f"pypdf {pypdf.__version__}: {len(reader.pages)} pages of text\n", flush=True)
subprocess.run(["Rscript", "--vanilla", "bcd.R", "bcd.txt"], check=True)

print("\nsecond computation of the two values outside tolerance (python-flint, 200 bits)")
ctx.prec = 200
lo, hi = arb("1.9"), arb("2.0")                       # solve erf(z / sqrt 2) = 0.95
for _ in range(150):
    mid = ((lo + hi) / 2).mid()
    if (mid / arb(2).sqrt()).erf() < arb("0.95"):
        lo = mid
    else:
        hi = mid
k = lo
print(" z =", k.str(25, radius=False))


def wald_covers(x, n, p):
    d = arb(x) / n - p
    lhs, rhs = d * d, k * k * (arb(x) / n) * (1 - arb(x) / n) / n
    if lhs < rhs:
        return True
    if lhs > rhs:
        return False
    raise ValueError("undecided")


def coverage(p, n):
    p = arb(p)
    return sum((arb(fmpz.bin_uiui(n, x)) * p**x * (1 - p)**(n - x)
                for x in range(n + 1) if wald_covers(x, n, p)), arb(0))


print(" C(0.5, 17)    =", coverage("0.5", 17).str(12, radius=False), " printed 0.953 (Introduction), 0.951 (Table 1)")
g = 5
a = int(float(((k * k + 2 * g - k * (k * k + 4 * g).sqrt()) / 2).mid()))
b = int(float(((k * k + 2 * g + k * (k * k + 4 * g).sqrt()) / 2).mid()))
pois = lambda j: (-arb(g)).exp() * arb(g)**j / arb(fmpz.fac_ui(j))
print(f" Table 3, gamma = 5: a, b = {a}, {b}")
print(" P(a < Y <= b) =", sum((pois(j) for j in range(a + 1, b + 1)), arb(0)).str(12, radius=False), " printed 0.875")
print(" P(a < Y)      =", (1 - sum((pois(j) for j in range(a + 1)), arb(0))).str(12, radius=False),
      " (the same sum without the upper limit)")


def cov_small(n):                                     # straight from the definition at p = 5/n
    p = arb(5) / n
    tot, term = arb(0), (1 - p)**n
    for x in range(60):
        if wald_covers(x, n, p):
            tot += term
        term = term * (n - x) / (x + 1) * p / (1 - p)
    return tot


for n in (10**3, 10**5, 10**7):
    print(f" C(5/n, n), n = {n:>8d}:", cov_small(n).str(10, radius=False))
print(f"\ntotal wall {time.time() - T0:.1f} s")
```

## Script: `bcd.R`

```r
# Brown, Cai & DasGupta (2001), Statistical Science 16(2): recompute the printed numbers.
#
# Pass criterion, fixed before the first run:
#   every value in Examples 1-3, Tables 1-5 and Appendix Table A.1 must agree with exact
#   recomputation to within 0.001 (one unit in the last printed place); any value that does
#   not is listed, and counts as a discrepancy only after a second, independent computation.
#
# usage: Rscript --vanilla bcd.R bcd.txt     (first_light.py makes bcd.txt and calls this)
txt <- readLines(commandArgs(trailingOnly = TRUE)[1], warn = FALSE)
t0 <- proc.time()[["elapsed"]]

z <- function(conf) qnorm(1 - (1 - conf) / 2)
interval <- function(x, n, conf, type) {
  k <- z(conf); a <- 1 - conf
  if (type == "wald") { ph <- x / n; h <- k * sqrt(ph * (1 - ph) / n); cbind(ph - h, ph + h) }
  else if (type == "wilson") {
    ph <- x / n; m <- (x + k^2 / 2) / (n + k^2)
    h <- k * sqrt(n) / (n + k^2) * sqrt(ph * (1 - ph) + k^2 / (4 * n)); cbind(m - h, m + h)
  } else if (type == "ac") {
    nt <- n + k^2; pt <- (x + k^2 / 2) / nt; h <- k * sqrt(pt * (1 - pt) / nt); cbind(pt - h, pt + h)
  } else if (type == "jeffreys") {
    lo <- qbeta(a / 2, x + .5, n - x + .5); hi <- qbeta(1 - a / 2, x + .5, n - x + .5)
    lo[x == 0] <- 0; hi[x == n] <- 1; cbind(lo, hi)
  }
}
coverage <- function(p, n, conf = 0.95, type = "wald") {
  x <- 0:n; ci <- interval(x, n, conf, type)
  sum(dbinom(x[ci[, 1] <= p & p <= ci[, 2]], n, p))
}

rows <- list()
add <- function(where, what, printed, computed)
  rows[[length(rows) + 1]] <<- data.frame(where = where, what = what, printed = printed, computed = computed)

## quoted in the text
q <- list(c("Intro", .106, 100, .952), c("Intro", .107, 100, .911), c("Intro", .5, 17, .953),
          c("Intro", .5, 40, .919), c("Intro", .005, 591, .945), c("Intro", .005, 592, .792),
          c("Intro", .005, 953, .948), c("Intro", .005, 954, .852),
          c("Example 1", .2, 30, .946), c("Example 1", .2, 98, .928),
          c("Example 2", .5, 17, .951), c("Example 2", .5, 18, .904), c("Example 2", .5, 40, .919),
          c("Example 3", .005, 592, .792))
for (r in q) add(r[1], sprintf("C(p=%s, n=%s)", r[2], r[3]), as.numeric(r[4]),
                 coverage(as.numeric(r[2]), as.numeric(r[3])))

## Table 1
n1 <- c(17, 20, 25, 30, 35, 37, 42, 44, 49, 10, 12, 13, 15, 18, 23, 28, 33, 40)
v1 <- c(.951, .959, .957, .957, .959, .953, .956, .951, .956, .891, .854, .908, .882, .904, .907, .913, .920, .919)
for (i in seq_along(n1)) add("Table 1", sprintf("C(0.5, %d)", n1[i]), v1[i], coverage(.5, n1[i]))
## Table 2
n2 <- c(592, 954, 1279, 1583, 1876); v2 <- c(.792, .852, .875, .889, .898)
for (i in 1:5) add("Table 2", sprintf("C(0.005, %d)", n2[i]), v2[i], coverage(.005, n2[i]))
## Table 3: P(a < Poisson(g) <= b)
k <- z(.95)
for (i in 1:3) {
  g <- c(5, 7, 10)[i]
  ab <- floor((k^2 + 2 * g + c(-1, 1) * k * sqrt(k^2 + 4 * g)) / 2)
  add("Table 3", sprintf("bound, gamma=%d", g), c(.875, .913, .926)[i], ppois(ab[2], g) - ppois(ab[1], g))
}
## Table 4: lambda_x
T4 <- rbind(c(.90, .105, .532, 1.102), c(.95, .051, .355, .818), c(.99, .010, .149, .436))
for (i in 1:3) for (x in 1:3)
  add("Table 4", sprintf("lambda_%d, level %.2f", x, T4[i, 1]), T4[i, x + 1], qchisq(1 - T4[i, 1], 2 * x) / 2)

## Tables 5 and A.1, parsed from the text of the paper
parse_limits <- function(start, stop) {
  out <- NULL; ns <- NULL
  for (line in txt[start:stop]) {
    if (grepl("n *= *[0-9]+", line) && grepl("^ *x", line)) {
      ns <- as.integer(sub("n *= *", "", regmatches(line, gregexpr("n *= *[0-9]+", line))[[1]])); next
    }
    tok <- strsplit(trimws(line), " +")[[1]]
    if (is.null(ns) || length(tok) < 3 || !all(grepl("^[0-9.]+$", tok))) next
    x <- as.integer(tok[1]); v <- as.numeric(tok[-1]); stopifnot(length(v) %% 2 == 0)
    use <- tail(ns, length(v) / 2)          # short rows belong to the larger n
    out <- rbind(out, data.frame(x = x, n = use, lo = v[c(TRUE, FALSE)], hi = v[c(FALSE, TRUE)]))
  }
  out
}
i5 <- grep("95% Limits of the Jeffreys prior interval", txt)
iA <- grep("95% Limits of the modi.*Jeffreys prior interval", txt)
T5 <- parse_limits(i5, i5 + 70); T5 <- T5[!duplicated(T5[c("x", "n")]), ]
A1 <- parse_limits(iA, iA + 62)
expect_cells <- sum(sapply(7:30, function(n) ceiling(n / 2) + 1))
cat("cells parsed: Table 5", nrow(T5), " Table A.1", nrow(A1), " expected each", expect_cells, "\n")
stopifnot(nrow(T5) == expect_cells, nrow(A1) == expect_cells); cat("parser ok\n")
for (tab in c("Table 5", "Table A.1")) {
  d <- if (tab == "Table 5") T5 else A1
  for (i in seq_len(nrow(d))) {
    x <- d$x[i]; n <- d$n[i]; ci <- interval(x, n, .95, "jeffreys")
    if (tab == "Table A.1") {
      if (x == 0) ci[2] <- 1 - 0.025^(1 / n)
      if (x == 1) ci[1] <- 0
    }
    add(tab, sprintf("lower, x=%d n=%d", x, n), d$lo[i], ci[1])
    add(tab, sprintf("upper, x=%d n=%d", x, n), d$hi[i], ci[2])
  }
}

res <- do.call(rbind, rows)
res$diff <- res$computed - res$printed
res$rounds <- abs(res$diff) <= 0.0005 + 1e-12      # matches the printed three decimals
res$pass <- abs(res$diff) <= 0.001 + 1e-12
cat("\n"); print(aggregate(cbind(values = 1, rounds_exactly = rounds, within_0.001 = pass) ~ where, res, sum))
cat("\ntotal values", nrow(res), " round exactly", sum(res$rounds), " within 0.001", sum(res$pass), "\n")
cat("\nvalues that do not round to the printed figure:\n")
print(res[!res$rounds, c("where", "what", "printed", "computed", "diff")], digits = 7, row.names = FALSE)
write.csv(res, "bcd_values.csv", row.names = FALSE)

## claims made in words
cat("\nTable 1 completeness, p = 0.5, n = 10..50\n")
C5 <- sapply(10:50, function(n) coverage(.5, n))
cat(" n with C >= 0.95:", (10:50)[C5 >= .95], "\n")
cat(" n with C <= 0.92:", (10:50)[C5 <= .92], "\n")
sup_cov <- function(n, conf) {                    # exact supremum over 0 < p < 1
  x <- 0:n; ci <- interval(x, n, conf, "wald")
  brk <- sort(unique(pmin(pmax(c(ci, 0, 1), 0), 1)))
  best <- c(0, NA)
  for (j in seq_len(length(brk) - 1)) {
    a <- brk[j]; b <- brk[j + 1]; mid <- (a + b) / 2
    inn <- x[ci[, 1] <= mid & mid <= ci[, 2]]
    f <- function(p) sum(dbinom(inn, n, p))
    o <- optimize(f, c(a, b), maximum = TRUE, tol = 1e-12)
    for (cand in list(c(o$objective, o$maximum), c(coverage(a, n, conf), a), c(coverage(b, n, conf), b)))
      if (cand[2] > 1e-12 && cand[2] < 1 - 1e-12 && cand[1] > best[1]) best <- cand
  }
  best
}
S <- t(sapply(2:60, function(n) sup_cov(n, .99)))
cat("\nExample 5, 99% Wald interval\n")
cat(sprintf(" largest sup over p for n = 2..45: %.6f at n = %d, p = %.6f\n",
            max(S[1:44, 1]), (2:45)[which.max(S[1:44, 1])], S[which.max(S[1:44, 1]), 2]))
cat(" first n in 2..60 with sup >= 0.99:", c((2:60)[S[, 1] >= .99], NA)[1], "\n")
avg <- function(n, conf) {                        # exact mean coverage over uniform p
  x <- 0:n; ci <- interval(x, n, conf, "wald"); lo <- pmax(ci[, 1], 0); hi <- pmin(ci[, 2], 1)
  sum(pbeta(hi, x + 1, n - x + 1) - pbeta(lo, x + 1, n - x + 1)) / (n + 1)
}
cat(sprintf(" mean coverage over p, n = 20: %.6f (printed 0.883)\n", avg(20, .99)))

## Monte Carlo check of the exact calculation (a small simulation study in itself)
set.seed(20261203, kind = "L'Ecuyer-CMRG")
R <- 4e6
cat("\nMonte Carlo, R =", format(R, big.mark = ","), "per cell\n")
mc <- NULL
for (cfg in list(c(.2, 30), c(.2, 98), c(.5, 17), c(.005, 592), c(.106, 100), c(.107, 100))) {
  p <- cfg[1]; n <- cfg[2]; x <- rbinom(R, n, p); ci <- interval(0:n, n, .95, "wald")
  hit <- mean((ci[, 1] <= p & p <= ci[, 2])[x + 1]); se <- sqrt(hit * (1 - hit) / R)
  ex <- coverage(p, n)
  mc <- rbind(mc, data.frame(p = p, n = n, exact = ex, monte_carlo = hit, se = se, z = (hit - ex) / se))
}
print(mc, digits = 6, row.names = FALSE)

## figure data
fig <- data.frame(n = 25:100)
for (ty in c("wald", "wilson")) fig[[ty]] <- sapply(25:100, function(n) coverage(.2, n, .95, ty))
write.csv(fig, "fig1.csv", row.names = FALSE)
cat(sprintf("\nelapsed %.1f s\n", proc.time()[["elapsed"]] - t0))
cat(R.version.string, "\n")
```

## Output

```
paper sha256 626d61d966ec920bb54e825399383cd0759450cae310c980298fac9beb0b76e0
pypdf 7.2.0: 33 pages of text

cells parsed: Table 5 252  Table A.1 252  expected each 252 
parser ok

       where values rounds_exactly within_0.001
1  Example 1      2              2            2
2  Example 2      3              3            3
3  Example 3      1              1            1
4      Intro      8              7            7
5    Table 1     18             18           18
6    Table 2      5              5            5
7    Table 3      3              2            2
8    Table 4      9              9            9
9    Table 5    504            485          504
10 Table A.1    504            488          504

total values 1057  round exactly 1020  within 0.001 1055 

values that do not round to the printed figure:
     where             what printed   computed          diff
     Intro   C(p=0.5, n=17)   0.953 0.95095825 -0.0020417480
   Table 3   bound, gamma=5   0.875 0.86989489 -0.0051051114
   Table 5   upper, x=3 n=7   0.766 0.76549875 -0.0005012493
   Table 5  lower, x=3 n=11   0.084 0.08348176 -0.0005182402
   Table 5   lower, x=4 n=7   0.234 0.23450125  0.0005012493
   Table 5  lower, x=4 n=12   0.124 0.12453732  0.0005373215
   Table 5  upper, x=0 n=17   0.136 0.13547844 -0.0005215621
   Table 5  lower, x=5 n=14   0.152 0.15148643 -0.0005135688
   Table 5  upper, x=5 n=14   0.616 0.61545998 -0.0005400212
   Table 5  upper, x=0 n=21   0.112 0.11147032 -0.0005296838
   Table 5  lower, x=1 n=24   0.004 0.00453319  0.0005331901
   Table 5  lower, x=2 n=19   0.022 0.02253195  0.0005319523
   Table 5  lower, x=2 n=23   0.018 0.01851461  0.0005146135
   Table 5  upper, x=6 n=24   0.444 0.44454950  0.0005494991
   Table 5  lower, x=4 n=25   0.056 0.05652047  0.0005204652
   Table 5  upper, x=4 n=30   0.286 0.28652893  0.0005289268
   Table 5  lower, x=6 n=26   0.102 0.10253016  0.0005301590
   Table 5  lower, x=9 n=27   0.180 0.17945910 -0.0005409036
   Table 5  upper, x=9 n=30   0.476 0.47654420  0.0005442028
   Table 5 lower, x=10 n=25   0.228 0.22748947 -0.0005105342
   Table 5 upper, x=12 n=27   0.630 0.62949603 -0.0005039651
 Table A.1   upper, x=3 n=7   0.766 0.76549875 -0.0005012493
 Table A.1  lower, x=3 n=11   0.084 0.08348176 -0.0005182402
 Table A.1   lower, x=4 n=7   0.234 0.23450125  0.0005012493
 Table A.1  lower, x=4 n=12   0.124 0.12453732  0.0005373215
 Table A.1  lower, x=5 n=14   0.152 0.15148643 -0.0005135688
 Table A.1  upper, x=5 n=14   0.616 0.61545998 -0.0005400212
 Table A.1  lower, x=2 n=19   0.022 0.02253195  0.0005319523
 Table A.1  lower, x=2 n=23   0.018 0.01851461  0.0005146135
 Table A.1  upper, x=6 n=24   0.444 0.44454950  0.0005494991
 Table A.1  lower, x=4 n=25   0.056 0.05652047  0.0005204652
 Table A.1  upper, x=4 n=30   0.286 0.28652893  0.0005289268
 Table A.1  lower, x=6 n=26   0.102 0.10253016  0.0005301590
 Table A.1  lower, x=9 n=27   0.180 0.17945910 -0.0005409036
 Table A.1  upper, x=9 n=30   0.476 0.47654420  0.0005442028
 Table A.1 lower, x=10 n=25   0.228 0.22748947 -0.0005105342
 Table A.1 upper, x=12 n=27   0.630 0.62949603 -0.0005039651

Table 1 completeness, p = 0.5, n = 10..50
 n with C >= 0.95: 17 20 25 30 35 37 42 44 49 
 n with C <= 0.92: 10 12 13 15 18 23 28 33 40 

Example 5, 99% Wald interval
 largest sup over p for n = 2..45: 0.989932 at n = 45, p = 0.436470
 first n in 2..60 with sup >= 0.99: 50 
 mean coverage over p, n = 20: 0.882757 (printed 0.883)

Monte Carlo, R = 4e+06 per cell
     p   n    exact monte_carlo          se          z
 0.200  30 0.946328    0.946244 0.000112768 -0.7439418
 0.200  98 0.928100    0.928092 0.000129168 -0.0591424
 0.500  17 0.950958    0.951264 0.000107658  2.8376701
 0.005 592 0.792155    0.792031 0.000202927 -0.6098466
 0.106 100 0.952195    0.952251 0.000106617  0.5274456
 0.107 100 0.910901    0.911103 0.000142298  1.4172240

elapsed 2.1 s
R version 4.3.2 (2023-10-31) 

second computation of the two values outside tolerance (python-flint, 200 bits)
 z = 1.959963984540054235524594
 C(0.5, 17)    = 0.950958251953  printed 0.953 (Introduction), 0.951 (Table 1)
 Table 3, gamma = 5: a, b = 2, 11
 P(a < Y <= b) = 0.869894888604  printed 0.875
 P(a < Y)      = 0.875347980517  (the same sum without the upper limit)
 C(5/n, n), n =     1000: 0.8706503716
 C(5/n, n), n =   100000: 0.8699024418
 C(5/n, n), n = 10000000: 0.8698949641

total wall 10.2 s
```

## Plot script: `plot.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["matplotlib==3.11.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""usage: uv run plot.py fig1.csv bcd_values.csv out.png"""
import csv, sys
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
mpl.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 15, "axes.labelsize": 13,
    "axes.edgecolor": "#1c2545", "axes.labelcolor": "#1c2545", "text.color": "#1c2545",
    "xtick.color": "#1c2545", "ytick.color": "#1c2545",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False, "lines.linewidth": 1.6})
NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"

f = list(csv.DictReader(open(sys.argv[1])))
v = list(csv.DictReader(open(sys.argv[2])))
fig, (a, b) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.15, 1.0]})
n = [int(r["n"]) for r in f]
a.axhline(0.95, color=GREY, lw=1, ls="--", label="nominal 0.95")
a.plot(n, [float(r["wilson"]) for r in f], color=GREY, lw=1.2, label="Wilson, computed")
a.plot(n, [float(r["wald"]) for r in f], color=NAVY, label="Wald, computed")
a.plot([30, 98], [0.946, 0.928], "o", ms=11, mfc="none", mec=GOLD, mew=2.4, label="published: 0.946, 0.928")
a.set_xlabel("n"); a.set_ylabel("exact coverage at p = 0.2"); a.set_ylim(0.855, 0.985)
a.set_title("Their Figure 1, recomputed", fontsize=13)
a.legend(frameon=False, fontsize=10, loc="lower right", ncol=1)

x = range(1, len(v) + 1)
d = [abs(float(r["diff"])) for r in v]
out = [i for i, e in enumerate(d) if e > 0.001 + 1e-12]
b.semilogy([i + 1 for i in range(len(d)) if i not in out], [max(d[i], 1e-7) for i in range(len(d)) if i not in out],
           ".", color=NAVY, ms=3, label=f"{len(d) - len(out)} printed values within tolerance")
b.semilogy([i + 1 for i in out], [d[i] for i in out], "D", color=NAVY, ms=8, label=f"{len(out)} outside it")
b.axhline(0.001, color=GOLD, lw=2.2, label="tolerance: 0.001")
for i, tag in zip(out, ["C(0.5, 17), Introduction", "Table 3, $\\gamma$ = 5"]):
    b.annotate(tag, (i + 1, d[i]), (i + 41, d[i]), fontsize=10, va="center")
b.set_ylim(1e-7, 1.0); b.set_xlabel("printed value, in order of the paper's tables")
b.set_ylabel("|computed − printed|"); b.set_title("All 1,057 printed values", fontsize=13)
b.legend(frameon=False, fontsize=10, loc="upper right")
fig.suptitle("Brown, Cai and DasGupta (2001), recomputed", fontsize=15)
fig.subplots_adjust(left=0.085, right=0.975, top=0.85, bottom=0.13, wspace=0.3)
fig.savefig(sys.argv[3])
```

## History, including what failed

- First run, 2026-12-03, extracted the paper's text with `pdftotext`. The script now uses `pypdf`; the 1,057 results are identical.
- The parser asserts that both appendix tables yield 252 cells before any comparison.
- The Monte Carlo seed is 20261203 (L'Ecuyer).

## Bench checks behind the pack

### `probe_r.R`

```r
# Real calls behind the statistics pack's bench lines and menu items.
.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
for (p in c("posterior", "loo", "lme4", "rstan", "survival"))
  cat(p, as.character(packageVersion(p)), "\n")

cat("\n-- NIST StRD Longley: certified coefficients against lm() --\n")
raw <- readLines("longley.dat")
cert_rows <- raw[31:51]
get <- function(i) {
  l <- grep(paste0("^ *B", i, " "), raw, value = TRUE)[1]
  as.numeric(strsplit(trimws(l), " +")[[1]][2])
}
cert <- sapply(0:6, get)
start <- grep("^Data: +y", raw)
d <- read.table(text = raw[(max(start) + 1):length(raw)])
names(d) <- c("y", paste0("x", 1:6))
fit <- lm(y ~ ., data = d)
lre <- -log10(abs(unname(coef(fit)) - cert) / abs(cert))
cat("rows:", nrow(d), " minimum correct digits over 7 coefficients:", round(min(lre), 2), "\n")

cat("\n-- survival: Cox model on the lung data --\n")
suppressMessages(library(survival))
cf <- coxph(Surv(time, status) ~ age + sex, data = lung)
print(round(coef(cf), 4))
print(cox.zph(cf))

cat("\n-- lme4: sleepstudy random slopes --\n")
suppressMessages(library(lme4))
m <- lmer(Reaction ~ Days + (Days | Subject), sleepstudy)
print(round(fixef(m), 4))
print(VarCorr(m))

cat("\n-- rstan: eight schools, non-centred --\n")
suppressMessages(library(rstan))
code <- "
data { int<lower=0> J; vector[J] y; vector<lower=0>[J] sigma; }
parameters { real mu; real<lower=0> tau; vector[J] eta; }
transformed parameters { vector[J] theta = mu + tau * eta; }
model { mu ~ normal(0, 5); tau ~ cauchy(0, 5); eta ~ std_normal(); y ~ normal(theta, sigma); }
generated quantities { vector[J] log_lik; for (j in 1:J) log_lik[j] = normal_lpdf(y[j] | theta[j], sigma[j]); }
"
dat <- list(J = 8, y = c(28, 8, -3, 7, -1, 1, 18, 12), sigma = c(15, 10, 16, 11, 9, 11, 10, 18))
t0 <- Sys.time()
sm <- stan_model(model_code = code)
cat("compile seconds:", round(as.numeric(Sys.time() - t0, units = "secs")), "\n")
s <- sampling(sm, data = dat, chains = 4, iter = 2000, seed = 20261204, refresh = 0, control = list(adapt_delta = 0.95))
cat("divergences:", get_num_divergent(s), "\n")
suppressMessages(library(posterior)); suppressMessages(library(loo))
dr <- as_draws_array(s)
print(as.data.frame(summarise_draws(subset_draws(dr, variable = c("mu", "tau")))), digits = 3)
ll <- extract_log_lik(s, merge_chains = FALSE)
lo <- loo(ll, r_eff = relative_eff(exp(ll)))
print(lo)
```

Output:

```
posterior 1.6.1 
loo 2.8.0 
lme4 1.1.37 
rstan 2.32.7 
survival 3.5.7 

-- NIST StRD Longley: certified coefficients against lm() --
rows: 16  minimum correct digits over 7 coefficients: 12.98 

-- survival: Cox model on the lung data --
    age     sex 
 0.0170 -0.5132 
       chisq df    p
age    0.209  1 0.65
sex    2.608  1 0.11
GLOBAL 2.771  2 0.25

-- lme4: sleepstudy random slopes --
Warning message:
package ‘lme4’ was built under R version 4.3.3 
(Intercept)        Days 
   251.4051     10.4673 
 Groups   Name        Std.Dev. Corr 
 Subject  (Intercept) 24.7407       
          Days         5.9221  0.066
 Residual             25.5918       

-- rstan: eight schools, non-centred --
Warning messages:
1: package ‘rstan’ was built under R version 4.3.3 
2: package ‘StanHeaders’ was built under R version 4.3.3 
compile seconds: 45 
divergences: 0 
Warning message:
package ‘posterior’ was built under R version 4.3.3 
Warning message:
package ‘loo’ was built under R version 4.3.3 
  variable mean median   sd  mad     q5  q95 rhat ess_bulk ess_tail
1       mu 4.48   4.47 3.26 3.27 -1.050 9.93    1     4627     2909
2      tau 3.55   2.73 3.10 2.45  0.243 9.68    1     2629     1786
Warning message:
Some Pareto k diagnostic values are too high. See help('pareto-k-diagnostic') for details.
 

Computed from 4000 by 8 log-likelihood matrix.

         Estimate  SE
elpd_loo    -30.7 1.4
p_loo         0.9 0.3
looic        61.4 2.9
------
MCSE of elpd_loo is NA.
MCSE and ESS estimates assume MCMC draws (r_eff in [0.8, 1.3]).

Pareto k diagnostic values:
                         Count Pct.    Min. ESS
(-Inf, 0.7]   (good)     6     75.0%   2578    
   (0.7, 1]   (bad)      2     25.0%   <NA>    
   (1, Inf)   (very bad) 0      0.0%   <NA>    
See help('pareto-k-diagnostic') for details.
```

The R packages were CRAN macOS binaries unpacked into the project library. `lme4` 1.1-37 first failed with a `Matrix` ABI mismatch and ran after installing `Matrix` 1.6-5 into the same library. The input file `longley.dat` is https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Longley.dat .

### `userlevel_r.sh`: the same first light with R installed without an administrator password

```sh
#!/bin/zsh
# Install R without an administrator password, entirely under a given empty folder, using micromamba
# and conda-forge, then run the statistics first light with that R.
# usage: userlevel_r.sh <new empty folder> <folder holding first_light.py and bcd.R>
set -e
D=$1
SRC=$2
mkdir -p $D/download $D/mm $D/home $D/root $D/work
export HOME=$D/home MAMBA_ROOT_PREFIX=$D/root
start=$(date +%s)
curl -sSL --fail -m 300 -o $D/download/micromamba.tar.bz2 https://micro.mamba.pm/api/micromamba/osx-arm64/latest
tar -xjf $D/download/micromamba.tar.bz2 -C $D/mm bin/micromamba
$D/mm/bin/micromamba --version
$D/mm/bin/micromamba create -y -q --no-rc -p $D/renv -c conda-forge --override-channels r-base > $D/create.log 2>&1
mid=$(date +%s)
echo "r_install_s=$((mid-start))"
cp $SRC/first_light.py $SRC/bcd.R $D/work/
cd $D/work
export PATH=$D/renv/bin:$PATH
which Rscript | sed "s|$D|<folder>|"
uv run first_light.py > run.log 2>&1
echo "run_s=$(($(date +%s)-mid))"
rg -n 'total values|R version|C\(0.5, 17\)|P\(a < Y <= b\)|parser ok|z$' run.log || true
```

Run on 2026-12-04 into a new folder (uv's cache was warm, so only the R install is a cold timing): micromamba 2.10.0, R 4.6.2, 95 package archives, 238 MB downloaded, R install 44 s, first light 27 s. Against the R 4.3.2 cold run above:

```
1057 rows, same labels and printed values, largest difference in computed values 1.0e-15
verdict columns identical: True
```

The printed tables, including the Monte Carlo cells, differ only in elapsed time and R version. The optional R packages were not installed on this route.


## Bench probe

### 2026-12-04 rework

The same pinned Python environment is shared by the four probes; the argument selects imports and real calls. `SHARED_UV_CACHE` names the operator's one shared uv cache. `RUN` is the retained run folder. Only those two host-location aliases replace personal absolute paths below; the commands and probe bodies are otherwise retained. One process ran at a time, with a 600-second limit per run. No benchmark or first-light criterion changed.

Save as `rework_env.sh` and set `SHARED_UV_CACHE` before sourcing it:

```sh
export RUN="$PWD"
export UV_CACHE_DIR="${SHARED_UV_CACHE:?set the shared package cache}"
export UV_PYTHON_INSTALL_DIR=$RUN/rework-python
export MPLCONFIGDIR=$RUN/mpl
export XDG_CACHE_HOME=$RUN/cache
export TMPDIR=$RUN/tmp
export R_LIBS_USER=$RUN/Rlib
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export R_USER=$RUN/rework-r-home
mkdir -p "$TMPDIR" "$MPLCONFIGDIR" "$XDG_CACHE_HOME" "$R_USER"
```

### `bench_probe.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "mpmath==1.3.0", "python-flint==0.9.0", "highspy==1.16.1", "sympy==1.14.0", "matplotlib==3.11.2", "python-sat==1.9.dev25", "z3-solver==5.4.2.0", "pypdf==7.2.0", "fonttools==4.69.1"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Shared environment; call one selected field's packages once. No network calls.
usage: uv run --managed-python --script bench_probe.py <slug>
"""
import importlib.metadata as md
import io
import platform
from pathlib import Path
import sys

slug = sys.argv[1]
assert slug in ("applied", "statistics", "logic-tcs", "math-physics")
print("Python", platform.python_version(), platform.machine(), flush=True)

def version(name):
    print(name, md.version(name), flush=True)

if slug in ("applied", "math-physics"):
    import numpy as np
    version("numpy")
    print("numpy solve", np.linalg.solve([[2., 0.], [0., 3.]], [4., 9.]).tolist())
    import scipy.integrate
    version("scipy")
    print("scipy quad x^2 on [0,1]", scipy.integrate.quad(lambda x: x*x, 0, 1)[0])
    import mpmath as mp
    version("mpmath")
    mp.mp.dps = 30
    print("mpmath sqrt(2)", mp.nstr(mp.sqrt(2), 25))
    import sympy as sy
    version("sympy")
    x = sy.Symbol("x")
    print("sympy derivative", sy.diff(sy.sin(x), x))
    if slug == "applied":
        import highspy
        version("highspy")
        h = highspy.Highs()
        h.setOptionValue("output_flag", False)
        h.addVar(0, 1)
        h.changeColCost(0, -1)
        h.run()
        print("HiGHS version", h.version(), "objective", h.getObjectiveValue(), "status", h.getModelStatus())

if slug in ("applied", "statistics", "math-physics"):
    from flint import arb, fmpq, ctx
    version("python-flint")
    ctx.prec = 128
    print("flint exact rational", fmpq(1, 3) * 3, "sqrt2 ball", arb(2).sqrt())

if slug == "statistics":
    from pypdf import PdfReader, PdfWriter
    version("pypdf")
    pdf = io.BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    writer.write(pdf)
    print("pypdf roundtrip pages", len(PdfReader(pdf).pages))
    from fontTools.ttLib import TTFont
    version("fonttools")
    import matplotlib
    font = TTFont(Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans.ttf")
    print("fonttools glyph count", len(font.getGlyphOrder()))
    font.close()

if slug == "logic-tcs":
    from pysat.solvers import Solver
    from pysat.card import CardEnc, EncType
    from pysat.formula import WCNF
    from pysat.examples.rc2 import RC2
    version("python-sat")
    with Solver(name="cd19", bootstrap_with=[[1], [-1]], with_proof=True) as solver:
        print("CaDiCaL 1.9.5 (cd19) contradictory units SAT", solver.solve(), "DRAT lines", len(solver.get_proof()))
    enc = CardEnc.atmost([1, 2, 3], 1, encoding=EncType.seqcounter)
    with Solver(name="cd19", bootstrap_with=enc.clauses) as solver:
        print("cardinality two forced true SAT", solver.solve(assumptions=[1, 2]))
    w = WCNF()
    w.append([1, 2]); w.append([-1], weight=1); w.append([-2], weight=2)
    with RC2(w) as solver:
        solver.compute()
        print("RC2 optimum", solver.cost)
    import z3
    version("z3-solver")
    x = z3.Int("x")
    solver = z3.Solver(); solver.add(x > 1, x < 1)
    print("z3 runtime", z3.get_version_string(), "inconsistent inequalities", solver.check())
    fp = z3.Fixedpoint(); fp.set(engine="spacer")
    bad = z3.Function("bad", z3.BoolSort()); fp.register_relation(bad)
    print("Spacer empty bad relation", fp.query(bad()))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
version("matplotlib")
fig, ax = plt.subplots(figsize=(2, 1))
ax.plot([0, 1], [0, 1])
fig.canvas.draw()
print("matplotlib rendered RGBA shape", tuple(fig.canvas.buffer_rgba().shape))
plt.close(fig)
print("BENCH PASS", slug)
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
timeout 600 uv run --managed-python --script bench_probe.py statistics
```

Recorded output:

```text
Python 3.12.15 arm64
python-flint 0.9.0
flint exact rational 1 sqrt2 ball [1.4142135623730950488016887242096980786 +/- 3.69e-38]
pypdf 7.2.0
pypdf roundtrip pages 1
fonttools 4.69.1
fonttools glyph count 6241
matplotlib 3.11.2
matplotlib rendered RGBA shape (100, 200, 4)
BENCH PASS statistics
```

All tools in this subfield's Bench were called successfully; none was removed or moved to Deeper.

### R bench installation and real calls, 2026-12-04

The full R-package probe uses the pre-existing macOS framework R 4.3.2. Its original system installation was not performed or witnessed by this run. All 46 explicit CRAN binary archives below were downloaded and reinstalled into `Rlib` in this session, then the probe was rerun against that library. `survival` 3.5.7 ships with this R. The R 4.6.2 alternative is base R only; the CRAN 4.3 binaries were not tested on it.

Save the manifest as `r-binaries.json`:

```json
[
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/Matrix_1.6-5.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/rbibutils_2.3.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/ps_1.9.1.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/farver_2.1.2.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/labeling_0.4.3.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/RColorBrewer_1.1-3.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/viridisLite_0.4.2.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/backports_1.5.0.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/magrittr_2.0.3.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/pkgconfig_2.0.3.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/utf8_1.2.6.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/generics_0.1.4.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/numDeriv_2016.8-1.1.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/Rdpack_2.6.4.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/gtable_0.3.6.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/callr_3.7.6.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/desc_1.4.3.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/processx_3.8.6.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/isoband_0.2.7.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/scales_1.4.0.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/withr_3.0.2.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/abind_1.4-8.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/checkmate_2.3.2.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/tibble_3.3.0.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/vctrs_0.6.5.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/tensorA_0.36.2.1.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/pillar_1.11.0.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/distributional_0.5.0.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/matrixStats_1.5.0.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/minqa_1.2.8.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/nloptr_2.2.1.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/reformulas_0.4.1.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/Rcpp_1.1.0.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/RcppEigen_0.3.4.0.2.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/StanHeaders_2.32.10.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/inline_0.3.21.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/gridExtra_2.3.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/RcppParallel_5.1.10.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/pkgbuild_1.4.8.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/QuickJSR_1.8.0.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/ggplot2_3.5.2.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/BH_1.87.0-1.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/posterior_1.6.1.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/loo_2.8.0.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/lme4_1.1-37.tgz",
  "https://cloud.r-project.org/bin/macosx/big-sur-arm64/contrib/4.3/rstan_2.32.7.tgz"
]
```

### `install_r_packages.R`

```r
# R 4.3.x, macOS arm64. Install explicit CRAN binary versions and their recorded dependencies.
# usage: Rscript --vanilla install_r_packages.R r-binaries.json data/R-binaries env/Rlib
args <- commandArgs(trailingOnly = TRUE)
urls <- trimws(readLines(args[1], warn = FALSE))
urls <- sub('^"', '', sub('",?$', '', urls[grepl('^ *"https://', urls)]))
dest <- args[2]; lib <- args[3]
dir.create(dest, recursive = TRUE, showWarnings = FALSE)
dir.create(lib, recursive = TRUE, showWarnings = FALSE)
files <- file.path(dest, basename(urls))
options(timeout = 90)
for (i in seq_along(urls)) {
  cat("fetch", basename(urls[i]), "\n")
  download.file(urls[i], files[i], quiet = TRUE, mode = "wb", method = "libcurl")
}
install.packages(files, repos = NULL, type = "binary", lib = lib)
cat("INSTALLED", length(files), "pinned binaries\n")
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
timeout 600 Rscript --vanilla install_r_packages.R r-binaries.json rework-r-downloads Rlib
```

Recorded output:

```text
fetch Matrix_1.6-5.tgz 
fetch rbibutils_2.3.tgz 
fetch ps_1.9.1.tgz 
fetch farver_2.1.2.tgz 
fetch labeling_0.4.3.tgz 
fetch RColorBrewer_1.1-3.tgz 
fetch viridisLite_0.4.2.tgz 
fetch backports_1.5.0.tgz 
fetch magrittr_2.0.3.tgz 
fetch pkgconfig_2.0.3.tgz 
fetch utf8_1.2.6.tgz 
fetch generics_0.1.4.tgz 
fetch numDeriv_2016.8-1.1.tgz 
fetch Rdpack_2.6.4.tgz 
fetch gtable_0.3.6.tgz 
fetch callr_3.7.6.tgz 
fetch desc_1.4.3.tgz 
fetch processx_3.8.6.tgz 
fetch isoband_0.2.7.tgz 
fetch scales_1.4.0.tgz 
fetch withr_3.0.2.tgz 
fetch abind_1.4-8.tgz 
fetch checkmate_2.3.2.tgz 
fetch tibble_3.3.0.tgz 
fetch vctrs_0.6.5.tgz 
fetch tensorA_0.36.2.1.tgz 
fetch pillar_1.11.0.tgz 
fetch distributional_0.5.0.tgz 
fetch matrixStats_1.5.0.tgz 
fetch minqa_1.2.8.tgz 
fetch nloptr_2.2.1.tgz 
fetch reformulas_0.4.1.tgz 
fetch Rcpp_1.1.0.tgz 
fetch RcppEigen_0.3.4.0.2.tgz 
fetch StanHeaders_2.32.10.tgz 
fetch inline_0.3.21.tgz 
fetch gridExtra_2.3.tgz 
fetch RcppParallel_5.1.10.tgz 
fetch pkgbuild_1.4.8.tgz 
fetch QuickJSR_1.8.0.tgz 
fetch ggplot2_3.5.2.tgz 
fetch BH_1.87.0-1.tgz 
fetch posterior_1.6.1.tgz 
fetch loo_2.8.0.tgz 
fetch lme4_1.1-37.tgz 
fetch rstan_2.32.7.tgz 
INSTALLED 46 pinned binaries
```

### `bench_r.R`

```r
.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
cat(R.version.string, "\n")
cat("R platform", R.version$platform, "\n")
cat("base lm slope", unname(coef(lm(c(1, 3, 5) ~ c(0, 1, 2)))[2]), "\n")
for (pkg in c("Matrix", "lme4", "rstan", "posterior", "loo", "survival")) {
  loadNamespace(pkg)
  cat(pkg, as.character(packageVersion(pkg)), "\n")
}
cat("Matrix determinant", as.numeric(Matrix::determinant(Matrix::Diagonal(x = c(2, 3)), logarithm = FALSE)$modulus), "\n")
fit <- lme4::lmer(Reaction ~ Days + (Days | Subject), data = lme4::sleepstudy)
cat("lme4 fixed effects", format(lme4::fixef(fit), digits = 8), "\n")
st <- rstan::stanc(model_code = "parameters {real x;} model {x ~ normal(0,1);}")
cat("rstan stanc status", st$status, "\n")
draws <- posterior::as_draws_matrix(matrix(seq_len(20), ncol = 2))
cat("posterior draws", posterior::ndraws(draws), "variables", posterior::nvariables(draws), "\n")
ll <- matrix(seq(-2, -1, length.out = 400), nrow = 100)
fitloo <- loo::loo(ll, r_eff = rep(1, 4), cores = 1)
cat("loo elpd_loo", format(fitloo$estimates["elpd_loo", "Estimate"], digits = 8), "\n")
fitcox <- survival::coxph(survival::Surv(time, status) ~ age + sex, data = survival::lung)
cat("survival coefficients", format(coef(fitcox), digits = 8), "\n")
cat("R BENCH PASS\n")
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
R --version
timeout 600 Rscript --vanilla bench_r.R
```

Recorded output:

```text
R version 4.3.2 (2023-10-31) -- "Eye Holes"
Copyright (C) 2023 The R Foundation for Statistical Computing
Platform: aarch64-apple-darwin20 (64-bit)

R is free software and comes with ABSOLUTELY NO WARRANTY.
You are welcome to redistribute it under the terms of the
GNU General Public License versions 2 or 3.
For more information about these matters see
https://www.gnu.org/licenses/.
```
```text
R version 4.3.2 (2023-10-31) 
R platform aarch64-apple-darwin20 
base lm slope 2 
Matrix 1.6.5 
lme4 1.1.37 
rstan 2.32.7 
posterior 1.6.1 
loo 2.8.0 
survival 3.5.7 
Matrix determinant 6 
lme4 fixed effects 251.405105  10.467286 
rstan stanc status TRUE 
posterior draws 10 variables 2 
loo elpd_loo -6.0106777 
survival coefficients  0.017045332 -0.513218517 
R BENCH PASS
```

The no-administrator base-R installation is documented by the retained micromamba environment's native `conda-meta/history`: micromamba created `userlevel-r/renv` from conda-forge with `r-base`. The original full `userlevel_r.sh` and installation record remain above. Its installation command, with locations expressed relative to the bench, was:

```sh
userlevel-r/mm/bin/micromamba create -y -q --no-rc -p userlevel-r/renv -c conda-forge --override-channels r-base
```

### `r_base_probe.R`

```r
cat(R.version.string, "\n")
cat("platform", R.version$platform, "\n")
cat("base lm slope", unname(coef(lm(c(1, 3, 5) ~ c(0, 1, 2)))[2]), "\n")
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
uv --version
userlevel-r/mm/bin/micromamba --version
userlevel-r/renv/bin/R --version
timeout 600 userlevel-r/renv/bin/Rscript --vanilla r_base_probe.R
```

Recorded output:

```text
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
2.10.0
R version 4.6.2 (2026-10-29) -- "Diversified Portfolio"
Copyright (C) 2026 The R Foundation for Statistical Computing
Platform: aarch64-apple-darwin20.0.0

R is free software and comes with ABSOLUTELY NO WARRANTY.
You are welcome to redistribute it under the terms of the
GNU General Public License versions 2 or 3.
For more information about these matters see
https://www.gnu.org/licenses/.

R version 4.6.2 (2026-10-29) 
platform aarch64-apple-darwin20.0.0 
base lm slope 2
```

### Wording-only statistical rerun, 2026-12-04

Only the two R comments about the supremum search and mean-coverage formula were corrected; executable R code is unchanged. The Python script's fonttools dependency is now pinned to the probed version; this is an environment pin, not a computation change. The original criterion and partial outcome remain.

### `rework-statistics/first_light.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["pypdf==7.2.0", "fonttools==4.69.1", "python-flint==0.9.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Fetch Brown, Cai & DasGupta (2001), recompute its printed numbers in R, then recompute any
large mismatch a second way in 200-bit ball arithmetic.

Needs uv, curl and R (base R only). Keep bcd.R beside this file. usage: uv run first_light.py
"""
import hashlib, logging, subprocess, time
import pypdf
from flint import arb, fmpz, ctx

T0 = time.time()
URL = "https://repository.upenn.edu/server/api/core/bitstreams/c3690c8b-efaf-485b-a984-39cfc22aae13/content"
subprocess.run(["curl", "-sSL", "--fail", "-m", "180", "-o", "bcd.pdf", URL], check=True)
print("paper sha256", hashlib.sha256(open("bcd.pdf", "rb").read()).hexdigest())
logging.getLogger("pypdf").setLevel(logging.ERROR)
reader = pypdf.PdfReader("bcd.pdf")
open("bcd.txt", "w").write("\n".join(p.extract_text(extraction_mode="layout") for p in reader.pages))
print(f"pypdf {pypdf.__version__}: {len(reader.pages)} pages of text\n", flush=True)
subprocess.run(["Rscript", "--vanilla", "bcd.R", "bcd.txt"], check=True)

print("\nsecond computation of the two values outside tolerance (python-flint, 200 bits)")
ctx.prec = 200
lo, hi = arb("1.9"), arb("2.0")                       # solve erf(z / sqrt 2) = 0.95
for _ in range(150):
    mid = ((lo + hi) / 2).mid()
    if (mid / arb(2).sqrt()).erf() < arb("0.95"):
        lo = mid
    else:
        hi = mid
k = lo
print(" z =", k.str(25, radius=False))


def wald_covers(x, n, p):
    d = arb(x) / n - p
    lhs, rhs = d * d, k * k * (arb(x) / n) * (1 - arb(x) / n) / n
    if lhs < rhs:
        return True
    if lhs > rhs:
        return False
    raise ValueError("undecided")


def coverage(p, n):
    p = arb(p)
    return sum((arb(fmpz.bin_uiui(n, x)) * p**x * (1 - p)**(n - x)
                for x in range(n + 1) if wald_covers(x, n, p)), arb(0))


print(" C(0.5, 17)    =", coverage("0.5", 17).str(12, radius=False), " printed 0.953 (Introduction), 0.951 (Table 1)")
g = 5
a = int(float(((k * k + 2 * g - k * (k * k + 4 * g).sqrt()) / 2).mid()))
b = int(float(((k * k + 2 * g + k * (k * k + 4 * g).sqrt()) / 2).mid()))
pois = lambda j: (-arb(g)).exp() * arb(g)**j / arb(fmpz.fac_ui(j))
print(f" Table 3, gamma = 5: a, b = {a}, {b}")
print(" P(a < Y <= b) =", sum((pois(j) for j in range(a + 1, b + 1)), arb(0)).str(12, radius=False), " printed 0.875")
print(" P(a < Y)      =", (1 - sum((pois(j) for j in range(a + 1)), arb(0))).str(12, radius=False),
      " (the same sum without the upper limit)")


def cov_small(n):                                     # straight from the definition at p = 5/n
    p = arb(5) / n
    tot, term = arb(0), (1 - p)**n
    for x in range(60):
        if wald_covers(x, n, p):
            tot += term
        term = term * (n - x) / (x + 1) * p / (1 - p)
    return tot


for n in (10**3, 10**5, 10**7):
    print(f" C(5/n, n), n = {n:>8d}:", cov_small(n).str(10, radius=False))
print(f"\ntotal wall {time.time() - T0:.1f} s")
```

### `rework-statistics/bcd.R`

```r
# Brown, Cai & DasGupta (2001), Statistical Science 16(2): recompute the printed numbers.
#
# Pass criterion, fixed before the first run:
#   every value in Examples 1-3, Tables 1-5 and Appendix Table A.1 must agree with exact
#   recomputation to within 0.001 (one unit in the last printed place); any value that does
#   not is listed, and counts as a discrepancy only after a second, independent computation.
#
# usage: Rscript --vanilla bcd.R bcd.txt     (first_light.py makes bcd.txt and calls this)
txt <- readLines(commandArgs(trailingOnly = TRUE)[1], warn = FALSE)
t0 <- proc.time()[["elapsed"]]

z <- function(conf) qnorm(1 - (1 - conf) / 2)
interval <- function(x, n, conf, type) {
  k <- z(conf); a <- 1 - conf
  if (type == "wald") { ph <- x / n; h <- k * sqrt(ph * (1 - ph) / n); cbind(ph - h, ph + h) }
  else if (type == "wilson") {
    ph <- x / n; m <- (x + k^2 / 2) / (n + k^2)
    h <- k * sqrt(n) / (n + k^2) * sqrt(ph * (1 - ph) + k^2 / (4 * n)); cbind(m - h, m + h)
  } else if (type == "ac") {
    nt <- n + k^2; pt <- (x + k^2 / 2) / nt; h <- k * sqrt(pt * (1 - pt) / nt); cbind(pt - h, pt + h)
  } else if (type == "jeffreys") {
    lo <- qbeta(a / 2, x + .5, n - x + .5); hi <- qbeta(1 - a / 2, x + .5, n - x + .5)
    lo[x == 0] <- 0; hi[x == n] <- 1; cbind(lo, hi)
  }
}
coverage <- function(p, n, conf = 0.95, type = "wald") {
  x <- 0:n; ci <- interval(x, n, conf, type)
  sum(dbinom(x[ci[, 1] <= p & p <= ci[, 2]], n, p))
}

rows <- list()
add <- function(where, what, printed, computed)
  rows[[length(rows) + 1]] <<- data.frame(where = where, what = what, printed = printed, computed = computed)

## quoted in the text
q <- list(c("Intro", .106, 100, .952), c("Intro", .107, 100, .911), c("Intro", .5, 17, .953),
          c("Intro", .5, 40, .919), c("Intro", .005, 591, .945), c("Intro", .005, 592, .792),
          c("Intro", .005, 953, .948), c("Intro", .005, 954, .852),
          c("Example 1", .2, 30, .946), c("Example 1", .2, 98, .928),
          c("Example 2", .5, 17, .951), c("Example 2", .5, 18, .904), c("Example 2", .5, 40, .919),
          c("Example 3", .005, 592, .792))
for (r in q) add(r[1], sprintf("C(p=%s, n=%s)", r[2], r[3]), as.numeric(r[4]),
                 coverage(as.numeric(r[2]), as.numeric(r[3])))

## Table 1
n1 <- c(17, 20, 25, 30, 35, 37, 42, 44, 49, 10, 12, 13, 15, 18, 23, 28, 33, 40)
v1 <- c(.951, .959, .957, .957, .959, .953, .956, .951, .956, .891, .854, .908, .882, .904, .907, .913, .920, .919)
for (i in seq_along(n1)) add("Table 1", sprintf("C(0.5, %d)", n1[i]), v1[i], coverage(.5, n1[i]))
## Table 2
n2 <- c(592, 954, 1279, 1583, 1876); v2 <- c(.792, .852, .875, .889, .898)
for (i in 1:5) add("Table 2", sprintf("C(0.005, %d)", n2[i]), v2[i], coverage(.005, n2[i]))
## Table 3: P(a < Poisson(g) <= b)
k <- z(.95)
for (i in 1:3) {
  g <- c(5, 7, 10)[i]
  ab <- floor((k^2 + 2 * g + c(-1, 1) * k * sqrt(k^2 + 4 * g)) / 2)
  add("Table 3", sprintf("bound, gamma=%d", g), c(.875, .913, .926)[i], ppois(ab[2], g) - ppois(ab[1], g))
}
## Table 4: lambda_x
T4 <- rbind(c(.90, .105, .532, 1.102), c(.95, .051, .355, .818), c(.99, .010, .149, .436))
for (i in 1:3) for (x in 1:3)
  add("Table 4", sprintf("lambda_%d, level %.2f", x, T4[i, 1]), T4[i, x + 1], qchisq(1 - T4[i, 1], 2 * x) / 2)

## Tables 5 and A.1, parsed from the text of the paper
parse_limits <- function(start, stop) {
  out <- NULL; ns <- NULL
  for (line in txt[start:stop]) {
    if (grepl("n *= *[0-9]+", line) && grepl("^ *x", line)) {
      ns <- as.integer(sub("n *= *", "", regmatches(line, gregexpr("n *= *[0-9]+", line))[[1]])); next
    }
    tok <- strsplit(trimws(line), " +")[[1]]
    if (is.null(ns) || length(tok) < 3 || !all(grepl("^[0-9.]+$", tok))) next
    x <- as.integer(tok[1]); v <- as.numeric(tok[-1]); stopifnot(length(v) %% 2 == 0)
    use <- tail(ns, length(v) / 2)          # short rows belong to the larger n
    out <- rbind(out, data.frame(x = x, n = use, lo = v[c(TRUE, FALSE)], hi = v[c(FALSE, TRUE)]))
  }
  out
}
i5 <- grep("95% Limits of the Jeffreys prior interval", txt)
iA <- grep("95% Limits of the modi.*Jeffreys prior interval", txt)
T5 <- parse_limits(i5, i5 + 70); T5 <- T5[!duplicated(T5[c("x", "n")]), ]
A1 <- parse_limits(iA, iA + 62)
expect_cells <- sum(sapply(7:30, function(n) ceiling(n / 2) + 1))
cat("cells parsed: Table 5", nrow(T5), " Table A.1", nrow(A1), " expected each", expect_cells, "\n")
stopifnot(nrow(T5) == expect_cells, nrow(A1) == expect_cells); cat("parser ok\n")
for (tab in c("Table 5", "Table A.1")) {
  d <- if (tab == "Table 5") T5 else A1
  for (i in seq_len(nrow(d))) {
    x <- d$x[i]; n <- d$n[i]; ci <- interval(x, n, .95, "jeffreys")
    if (tab == "Table A.1") {
      if (x == 0) ci[2] <- 1 - 0.025^(1 / n)
      if (x == 1) ci[1] <- 0
    }
    add(tab, sprintf("lower, x=%d n=%d", x, n), d$lo[i], ci[1])
    add(tab, sprintf("upper, x=%d n=%d", x, n), d$hi[i], ci[2])
  }
}

res <- do.call(rbind, rows)
res$diff <- res$computed - res$printed
res$rounds <- abs(res$diff) <= 0.0005 + 1e-12      # matches the printed three decimals
res$pass <- abs(res$diff) <= 0.001 + 1e-12
cat("\n"); print(aggregate(cbind(values = 1, rounds_exactly = rounds, within_0.001 = pass) ~ where, res, sum))
cat("\ntotal values", nrow(res), " round exactly", sum(res$rounds), " within 0.001", sum(res$pass), "\n")
cat("\nvalues that do not round to the printed figure:\n")
print(res[!res$rounds, c("where", "what", "printed", "computed", "diff")], digits = 7, row.names = FALSE)
write.csv(res, "bcd_values.csv", row.names = FALSE)

## claims made in words
cat("\nTable 1 completeness, p = 0.5, n = 10..50\n")
C5 <- sapply(10:50, function(n) coverage(.5, n))
cat(" n with C >= 0.95:", (10:50)[C5 >= .95], "\n")
cat(" n with C <= 0.92:", (10:50)[C5 <= .92], "\n")
sup_cov <- function(n, conf) {                    # numerical supremum search over 0 < p < 1
  x <- 0:n; ci <- interval(x, n, conf, "wald")
  brk <- sort(unique(pmin(pmax(c(ci, 0, 1), 0), 1)))
  best <- c(0, NA)
  for (j in seq_len(length(brk) - 1)) {
    a <- brk[j]; b <- brk[j + 1]; mid <- (a + b) / 2
    inn <- x[ci[, 1] <= mid & mid <= ci[, 2]]
    f <- function(p) sum(dbinom(inn, n, p))
    o <- optimize(f, c(a, b), maximum = TRUE, tol = 1e-12)
    for (cand in list(c(o$objective, o$maximum), c(coverage(a, n, conf), a), c(coverage(b, n, conf), b)))
      if (cand[2] > 1e-12 && cand[2] < 1 - 1e-12 && cand[1] > best[1]) best <- cand
  }
  best
}
S <- t(sapply(2:60, function(n) sup_cov(n, .99)))
cat("\nExample 5, 99% Wald interval\n")
cat(sprintf(" largest sup over p for n = 2..45: %.6f at n = %d, p = %.6f\n",
            max(S[1:44, 1]), (2:45)[which.max(S[1:44, 1])], S[which.max(S[1:44, 1]), 2]))
cat(" first n in 2..60 with sup >= 0.99:", c((2:60)[S[, 1] >= .99], NA)[1], "\n")
avg <- function(n, conf) {                        # mean coverage formula evaluated numerically over uniform p
  x <- 0:n; ci <- interval(x, n, conf, "wald"); lo <- pmax(ci[, 1], 0); hi <- pmin(ci[, 2], 1)
  sum(pbeta(hi, x + 1, n - x + 1) - pbeta(lo, x + 1, n - x + 1)) / (n + 1)
}
cat(sprintf(" mean coverage over p, n = 20: %.6f (printed 0.883)\n", avg(20, .99)))

## Monte Carlo check of the exact calculation (a small simulation study in itself)
set.seed(20261203, kind = "L'Ecuyer-CMRG")
R <- 4e6
cat("\nMonte Carlo, R =", format(R, big.mark = ","), "per cell\n")
mc <- NULL
for (cfg in list(c(.2, 30), c(.2, 98), c(.5, 17), c(.005, 592), c(.106, 100), c(.107, 100))) {
  p <- cfg[1]; n <- cfg[2]; x <- rbinom(R, n, p); ci <- interval(0:n, n, .95, "wald")
  hit <- mean((ci[, 1] <= p & p <= ci[, 2])[x + 1]); se <- sqrt(hit * (1 - hit) / R)
  ex <- coverage(p, n)
  mc <- rbind(mc, data.frame(p = p, n = n, exact = ex, monte_carlo = hit, se = se, z = (hit - ex) / se))
}
print(mc, digits = 6, row.names = FALSE)

## figure data
fig <- data.frame(n = 25:100)
for (ty in c("wald", "wilson")) fig[[ty]] <- sapply(25:100, function(n) coverage(.2, n, .95, ty))
write.csv(fig, "fig1.csv", row.names = FALSE)
cat(sprintf("\nelapsed %.1f s\n", proc.time()[["elapsed"]] - t0))
cat(R.version.string, "\n")
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
cd rework-statistics
timeout 600 uv run --managed-python --script first_light.py
```

Recorded output:

```text
Installed 3 packages in 42ms
paper sha256 626d61d966ec920bb54e825399383cd0759450cae310c980298fac9beb0b76e0
pypdf 7.2.0: 33 pages of text

cells parsed: Table 5 252  Table A.1 252  expected each 252 
parser ok

       where values rounds_exactly within_0.001
1  Example 1      2              2            2
2  Example 2      3              3            3
3  Example 3      1              1            1
4      Intro      8              7            7
5    Table 1     18             18           18
6    Table 2      5              5            5
7    Table 3      3              2            2
8    Table 4      9              9            9
9    Table 5    504            485          504
10 Table A.1    504            488          504

total values 1057  round exactly 1020  within 0.001 1055 

values that do not round to the printed figure:
     where             what printed   computed          diff
     Intro   C(p=0.5, n=17)   0.953 0.95095825 -0.0020417480
   Table 3   bound, gamma=5   0.875 0.86989489 -0.0051051114
   Table 5   upper, x=3 n=7   0.766 0.76549875 -0.0005012493
   Table 5  lower, x=3 n=11   0.084 0.08348176 -0.0005182402
   Table 5   lower, x=4 n=7   0.234 0.23450125  0.0005012493
   Table 5  lower, x=4 n=12   0.124 0.12453732  0.0005373215
   Table 5  upper, x=0 n=17   0.136 0.13547844 -0.0005215621
   Table 5  lower, x=5 n=14   0.152 0.15148643 -0.0005135688
   Table 5  upper, x=5 n=14   0.616 0.61545998 -0.0005400212
   Table 5  upper, x=0 n=21   0.112 0.11147032 -0.0005296838
   Table 5  lower, x=1 n=24   0.004 0.00453319  0.0005331901
   Table 5  lower, x=2 n=19   0.022 0.02253195  0.0005319523
   Table 5  lower, x=2 n=23   0.018 0.01851461  0.0005146135
   Table 5  upper, x=6 n=24   0.444 0.44454950  0.0005494991
   Table 5  lower, x=4 n=25   0.056 0.05652047  0.0005204652
   Table 5  upper, x=4 n=30   0.286 0.28652893  0.0005289268
   Table 5  lower, x=6 n=26   0.102 0.10253016  0.0005301590
   Table 5  lower, x=9 n=27   0.180 0.17945910 -0.0005409036
   Table 5  upper, x=9 n=30   0.476 0.47654420  0.0005442028
   Table 5 lower, x=10 n=25   0.228 0.22748947 -0.0005105342
   Table 5 upper, x=12 n=27   0.630 0.62949603 -0.0005039651
 Table A.1   upper, x=3 n=7   0.766 0.76549875 -0.0005012493
 Table A.1  lower, x=3 n=11   0.084 0.08348176 -0.0005182402
 Table A.1   lower, x=4 n=7   0.234 0.23450125  0.0005012493
 Table A.1  lower, x=4 n=12   0.124 0.12453732  0.0005373215
 Table A.1  lower, x=5 n=14   0.152 0.15148643 -0.0005135688
 Table A.1  upper, x=5 n=14   0.616 0.61545998 -0.0005400212
 Table A.1  lower, x=2 n=19   0.022 0.02253195  0.0005319523
 Table A.1  lower, x=2 n=23   0.018 0.01851461  0.0005146135
 Table A.1  upper, x=6 n=24   0.444 0.44454950  0.0005494991
 Table A.1  lower, x=4 n=25   0.056 0.05652047  0.0005204652
 Table A.1  upper, x=4 n=30   0.286 0.28652893  0.0005289268
 Table A.1  lower, x=6 n=26   0.102 0.10253016  0.0005301590
 Table A.1  lower, x=9 n=27   0.180 0.17945910 -0.0005409036
 Table A.1  upper, x=9 n=30   0.476 0.47654420  0.0005442028
 Table A.1 lower, x=10 n=25   0.228 0.22748947 -0.0005105342
 Table A.1 upper, x=12 n=27   0.630 0.62949603 -0.0005039651

Table 1 completeness, p = 0.5, n = 10..50
 n with C >= 0.95: 17 20 25 30 35 37 42 44 49 
 n with C <= 0.92: 10 12 13 15 18 23 28 33 40 

Example 5, 99% Wald interval
 largest sup over p for n = 2..45: 0.989932 at n = 45, p = 0.436470
 first n in 2..60 with sup >= 0.99: 50 
 mean coverage over p, n = 20: 0.882757 (printed 0.883)

Monte Carlo, R = 4e+06 per cell
     p   n    exact monte_carlo          se          z
 0.200  30 0.946328    0.946244 0.000112768 -0.7439418
 0.200  98 0.928100    0.928092 0.000129168 -0.0591424
 0.500  17 0.950958    0.951264 0.000107658  2.8376701
 0.005 592 0.792155    0.792031 0.000202927 -0.6098466
 0.106 100 0.952195    0.952251 0.000106617  0.5274456
 0.107 100 0.910901    0.911103 0.000142298  1.4172240

elapsed 1.9 s
R version 4.3.2 (2023-10-31) 

second computation of the two values outside tolerance (python-flint, 200 bits)
 z = 1.959963984540054235524594
 C(0.5, 17)    = 0.950958251953  printed 0.953 (Introduction), 0.951 (Table 1)
 Table 3, gamma = 5: a, b = 2, 11
 P(a < Y <= b) = 0.869894888604  printed 0.875
 P(a < Y)      = 0.875347980517  (the same sum without the upper limit)
 C(5/n, n), n =     1000: 0.8706503716
 C(5/n, n), n =   100000: 0.8699024418
 C(5/n, n), n = 10000000: 0.8698949641

total wall 8.0 s
```

### `compare_rework.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# ///
from pathlib import Path
import csv
import hashlib
import json
import re

root = Path(__file__).parent
old = json.loads((root / "cold/applied-012400/work/results.json").read_text())
new = json.loads((root / "rework-applied/results.json").read_text())
print("applied computed values identical:", old["computed"] == new["computed"])
assert old["computed"] == new["computed"]
print("applied agreement digits identical:", old["digits"] == new["digits"])
assert old["digits"] == new["digits"]
print("applied all ten meet unchanged 10-digit criterion:", all(v >= 10 for v in new["digits"].values()))
print("applied problem 5:", new["second"]["5"])

for name in ("bcd_values.csv", "fig1.csv"):
    a = (root / "statistics" / name).read_bytes()
    b = (root / "rework-statistics" / name).read_bytes()
    print("statistics", name, "byte-identical:", a == b, "sha256", hashlib.sha256(b).hexdigest())
    assert a == b
rows = list(csv.DictReader((root / "rework-statistics/bcd_values.csv").open()))
print("statistics rows", len(rows), "within tolerance", sum(r["pass"] == "TRUE" for r in rows))
old = (root / "statistics/bcd.R").read_text()
new = (root / "rework-statistics/bcd.R").read_text()
print("statistics executable R code unchanged:", re.sub(r"#.*", "", old) == re.sub(r"#.*", "", new))
assert re.sub(r"#.*", "", old) == re.sub(r"#.*", "", new)

def scientific_lines(path):
    text = path.read_text()
    text = text[text.index("paper sha256"):]
    return [line for line in text.splitlines() if not re.match(r"(?:elapsed |total wall )", line)]

same = scientific_lines(root / "cold/statistics-013131/work/run.log") == scientific_lines(root / "rework-statistics/run.log")
print("statistics printed scientific output identical (elapsed timers excluded):", same)
assert same
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
uv run --managed-python --script compare_rework.py
```

Recorded output:

```text
applied computed values identical: True
applied agreement digits identical: True
applied all ten meet unchanged 10-digit criterion: True
applied problem 5: outward bounds 0.214335234590459639461526400184 <= value <= 0.214335234590659639461526400185 (10666 arcs)
statistics bcd_values.csv byte-identical: True sha256 3c863f52610f2d64fd5ae53a1c0691f842f2993767581167238ea5464605cf1a
statistics fig1.csv byte-identical: True sha256 f9cd61ac32feaf79088a871ecd009180a7e01ddf2155ff44223f24bc92e757c9
statistics rows 1057 within tolerance 1055
statistics executable R code unchanged: True
statistics printed scientific output identical (elapsed timers excluded): True
```

### Figure labels, 2026-12-04

The same data now carry the labels `finite-sum coverage` and `compared values`; no data or numerical settings changed.

### `rework-statistics/plot.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["matplotlib==3.11.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""usage: uv run plot.py fig1.csv bcd_values.csv out.png"""
import csv, sys
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
mpl.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 15, "axes.labelsize": 13,
    "axes.edgecolor": "#1c2545", "axes.labelcolor": "#1c2545", "text.color": "#1c2545",
    "xtick.color": "#1c2545", "ytick.color": "#1c2545",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False, "lines.linewidth": 1.6})
NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"

f = list(csv.DictReader(open(sys.argv[1])))
v = list(csv.DictReader(open(sys.argv[2])))
fig, (a, b) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.15, 1.0]})
n = [int(r["n"]) for r in f]
a.axhline(0.95, color=GREY, lw=1, ls="--", label="nominal 0.95")
a.plot(n, [float(r["wilson"]) for r in f], color=GREY, lw=1.2, label="Wilson, computed")
a.plot(n, [float(r["wald"]) for r in f], color=NAVY, label="Wald, computed")
a.plot([30, 98], [0.946, 0.928], "o", ms=11, mfc="none", mec=GOLD, mew=2.4, label="published: 0.946, 0.928")
a.set_xlabel("n"); a.set_ylabel("finite-sum coverage at p = 0.2"); a.set_ylim(0.855, 0.985)
a.set_title("Their Figure 1, recomputed", fontsize=13)
a.legend(frameon=False, fontsize=10, loc="lower right", ncol=1)

x = range(1, len(v) + 1)
d = [abs(float(r["diff"])) for r in v]
out = [i for i, e in enumerate(d) if e > 0.001 + 1e-12]
b.semilogy([i + 1 for i in range(len(d)) if i not in out], [max(d[i], 1e-7) for i in range(len(d)) if i not in out],
           ".", color=NAVY, ms=3, label=f"{len(d) - len(out)} printed values within tolerance")
b.semilogy([i + 1 for i in out], [d[i] for i in out], "D", color=NAVY, ms=8, label=f"{len(out)} outside it")
b.axhline(0.001, color=GOLD, lw=2.2, label="tolerance: 0.001")
for i, tag in zip(out, ["C(0.5, 17), Introduction", "Table 3, $\\gamma$ = 5"]):
    b.annotate(tag, (i + 1, d[i]), (i + 41, d[i]), fontsize=10, va="center")
b.set_ylim(1e-7, 1.0); b.set_xlabel("printed value, in order of the paper's tables")
b.set_ylabel("|computed − printed|"); b.set_title("All 1,057 compared values", fontsize=13)
b.legend(frameon=False, fontsize=10, loc="upper right")
fig.suptitle("Brown, Cai and DasGupta (2001), recomputed", fontsize=15)
fig.subplots_adjust(left=0.085, right=0.975, top=0.85, bottom=0.13, wspace=0.3)
fig.savefig(sys.argv[3])
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
uv run --managed-python --script rework-statistics/plot.py rework-statistics/fig1.csv rework-statistics/bcd_values.csv ../../house-of-houses/apps/agenticu/public/research/receipts/mathematics-statistics.png
```

Recorded output:

```text
Installed 11 packages in 380ms
```

### `check_plot.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# ///
from pathlib import Path
import struct

path = Path("../../house-of-houses/apps/agenticu/public/research/receipts/mathematics-statistics.png")
data = path.read_bytes()
width, height = struct.unpack(">II", data[16:24])
assert data[:8] == b"\x89PNG\r\n\x1a\n"
assert (width, height) == (1200, 672)
assert len(data) < 200_000
print("mathematics-statistics.png", width, height, "bytes", len(data))
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
uv run --managed-python --script check_plot.py
```

Recorded output:

```text
mathematics-statistics.png 1200 672 bytes 145537
```

## Recovered cold-run timing, 2026-12-04

Timing provenance recovered, 2026-12-04: `cold/statistics-013131/work/timing.txt` records 6 seconds for `uv sync --script first_light.py` and 60 seconds for `uv run first_light.py`; that same folder's `run.log` contains the displayed 10.2-second internal timer. The page's 2 minutes is the 66-second sum rounded up. The wrapper measures complete commands; the script's timer starts after imports, so it covers a shorter interval. The figure covers managed-Python/environment setup and the first-result command from a new folder, not plotting or later bench probes. R 4.3.2 was already installed; neither R installation nor the optional R-package bench is included.

```sh
cat cold/statistics-013131/work/timing.txt
cat cold/statistics-013131/work/run.log
```
```text
install_s=6 run_s=60 exit=0

paper sha256 626d61d966ec920bb54e825399383cd0759450cae310c980298fac9beb0b76e0
pypdf 7.2.0: 33 pages of text

cells parsed: Table 5 252  Table A.1 252  expected each 252 
parser ok

       where values rounds_exactly within_0.001
1  Example 1      2              2            2
2  Example 2      3              3            3
3  Example 3      1              1            1
4      Intro      8              7            7
5    Table 1     18             18           18
6    Table 2      5              5            5
7    Table 3      3              2            2
8    Table 4      9              9            9
9    Table 5    504            485          504
10 Table A.1    504            488          504

total values 1057  round exactly 1020  within 0.001 1055 

values that do not round to the printed figure:
     where             what printed   computed          diff
     Intro   C(p=0.5, n=17)   0.953 0.95095825 -0.0020417480
   Table 3   bound, gamma=5   0.875 0.86989489 -0.0051051114
   Table 5   upper, x=3 n=7   0.766 0.76549875 -0.0005012493
   Table 5  lower, x=3 n=11   0.084 0.08348176 -0.0005182402
   Table 5   lower, x=4 n=7   0.234 0.23450125  0.0005012493
   Table 5  lower, x=4 n=12   0.124 0.12453732  0.0005373215
   Table 5  upper, x=0 n=17   0.136 0.13547844 -0.0005215621
   Table 5  lower, x=5 n=14   0.152 0.15148643 -0.0005135688
   Table 5  upper, x=5 n=14   0.616 0.61545998 -0.0005400212
   Table 5  upper, x=0 n=21   0.112 0.11147032 -0.0005296838
   Table 5  lower, x=1 n=24   0.004 0.00453319  0.0005331901
   Table 5  lower, x=2 n=19   0.022 0.02253195  0.0005319523
   Table 5  lower, x=2 n=23   0.018 0.01851461  0.0005146135
   Table 5  upper, x=6 n=24   0.444 0.44454950  0.0005494991
   Table 5  lower, x=4 n=25   0.056 0.05652047  0.0005204652
   Table 5  upper, x=4 n=30   0.286 0.28652893  0.0005289268
   Table 5  lower, x=6 n=26   0.102 0.10253016  0.0005301590
   Table 5  lower, x=9 n=27   0.180 0.17945910 -0.0005409036
   Table 5  upper, x=9 n=30   0.476 0.47654420  0.0005442028
   Table 5 lower, x=10 n=25   0.228 0.22748947 -0.0005105342
   Table 5 upper, x=12 n=27   0.630 0.62949603 -0.0005039651
 Table A.1   upper, x=3 n=7   0.766 0.76549875 -0.0005012493
 Table A.1  lower, x=3 n=11   0.084 0.08348176 -0.0005182402
 Table A.1   lower, x=4 n=7   0.234 0.23450125  0.0005012493
 Table A.1  lower, x=4 n=12   0.124 0.12453732  0.0005373215
 Table A.1  lower, x=5 n=14   0.152 0.15148643 -0.0005135688
 Table A.1  upper, x=5 n=14   0.616 0.61545998 -0.0005400212
 Table A.1  lower, x=2 n=19   0.022 0.02253195  0.0005319523
 Table A.1  lower, x=2 n=23   0.018 0.01851461  0.0005146135
 Table A.1  upper, x=6 n=24   0.444 0.44454950  0.0005494991
 Table A.1  lower, x=4 n=25   0.056 0.05652047  0.0005204652
 Table A.1  upper, x=4 n=30   0.286 0.28652893  0.0005289268
 Table A.1  lower, x=6 n=26   0.102 0.10253016  0.0005301590
 Table A.1  lower, x=9 n=27   0.180 0.17945910 -0.0005409036
 Table A.1  upper, x=9 n=30   0.476 0.47654420  0.0005442028
 Table A.1 lower, x=10 n=25   0.228 0.22748947 -0.0005105342
 Table A.1 upper, x=12 n=27   0.630 0.62949603 -0.0005039651

Table 1 completeness, p = 0.5, n = 10..50
 n with C >= 0.95: 17 20 25 30 35 37 42 44 49 
 n with C <= 0.92: 10 12 13 15 18 23 28 33 40 

Example 5, 99% Wald interval
 largest sup over p for n = 2..45: 0.989932 at n = 45, p = 0.436470
 first n in 2..60 with sup >= 0.99: 50 
 mean coverage over p, n = 20: 0.882757 (printed 0.883)

Monte Carlo, R = 4e+06 per cell
     p   n    exact monte_carlo          se          z
 0.200  30 0.946328    0.946244 0.000112768 -0.7439418
 0.200  98 0.928100    0.928092 0.000129168 -0.0591424
 0.500  17 0.950958    0.951264 0.000107658  2.8376701
 0.005 592 0.792155    0.792031 0.000202927 -0.6098466
 0.106 100 0.952195    0.952251 0.000106617  0.5274456
 0.107 100 0.910901    0.911103 0.000142298  1.4172240

elapsed 2.1 s
R version 4.3.2 (2023-10-31) 

second computation of the two values outside tolerance (python-flint, 200 bits)
 z = 1.959963984540054235524594
 C(0.5, 17)    = 0.950958251953  printed 0.953 (Introduction), 0.951 (Table 1)
 Table 3, gamma = 5: a, b = 2, 11
 P(a < Y <= b) = 0.869894888604  printed 0.875
 P(a < Y)      = 0.875347980517  (the same sum without the upper limit)
 C(5/n, n), n =     1000: 0.8706503716
 C(5/n, n), n =   100000: 0.8699024418
 C(5/n, n), n = 10000000: 0.8698949641

total wall 10.2 s
```
