# M1 | One-day synthetic rental forecast

**Input** — a whole day number from 1 through 180. Use forecast(models[1], [121], 1) after training. A continuous prediction of 57.71 represents about 58 rentals. Reject missing, fractional, text, Boolean or out-of-range single inputs. See worksheet-04.csv.

**Fit** — ordinary least squares on 120 days with an intercept. No imputation, scaling or fitted encoding. The deterministic workday flag uses day modulo 7 below 5. M0 used just that flag. M1 adds the supplied seasonal term.

    estimate = 67.452674 + 7.030852 × workday + 18.146092 × sin(day / 28)

**Failure analysis** — M0 missed by 47.35 on wet day 139. Yesterday won on 24 of 30 days against M0 and 9 against M1. M1 validation MAE was 16.33 on six rainy days versus 4.86 on 24 dry days. Errors were also larger below 55 rentals (8.38 versus 6.08). These retrospective groups use outcomes only for diagnosis. Small groups give unstable comparisons.

**Limits** — same-day rain and temperature are unknown at opening. Even perfect calendar knowledge cannot recover random rain, temperature deviations or the independent demand noise. The uniform noise alone has expected absolute magnitude 4 before rounding. This is not a guaranteed minimum score on 30 days. A changed seasonal period, holidays or supply limits could invalidate the relationship. No deployment or real-world accuracy claim follows from this exercise.
