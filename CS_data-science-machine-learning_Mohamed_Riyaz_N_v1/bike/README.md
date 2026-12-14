# Bike demand before opening | Mohamed Riyaz N

Open Slides.html in a browser, then Workbook.xlsx for the six checkpoints. All observations are synthetic. The fictional operator CityLoop needs a daily rental estimate to plan availability before opening. Rentals can include repeat use of a bike, so this forecast alone cannot determine fleet size.

## What changed the forecast

The strongest simple forecast, yesterday's actual rentals, missed by **12.33 rentals per day** on average. The training mean missed by 23.81. Yesterday's count becomes available after each day closes, so this comparison assumes daily updates. MAE averages the absolute distance between prediction and actual demand. Lower is better.

| Training days 1–120 | Validation days 121–150 | Test days 151–180 |
|---|---|---|
| Explore and fit once | Compare on 30 days | Score frozen M1 once |

A shuffle would let future seasons inform earlier forecasts. Even the workday model (M0) missed by 23.93 because every validation day fell below the training mean. The brief supplies the seasonal curve. Adding just sin(day/28) lets the model represent the seasonal dip using the calendar alone. Validation MAE fell to **7.15**. This is a known pattern supplied by the exercise, not an independently discovered cycle.

The PDF reserves test for the end. The six dashboard checkpoints specify final evaluation on Day 11. After validation selection, M1 was scored once with no refit. **Final MAE was 9.25** over 30 held-out days. See test.csv for each absolute error. No test feedback informed model choice.

## Training observations

See training.png and profile.csv. The 38 wet days averaged 68.21 rentals against 83.13 on 82 dry days. The 86 workdays averaged 80.41 against 73.35 on 34 weekend days. These descriptive differences mix weather and season. Weather is observed too late to use as an input.

## Run from this folder

Use Python 3.12 in a fresh virtual environment.

    python -m pip install -r requirements.txt
    python run.py

The script runs the original generator twice, checks identical LF-normalized bytes, regenerates training plots and validation results and prints a day 121 forecast of 57.706675 rentals. It leaves the archived test results alone. To reproduce the frozen evaluation independently, copy only run.py and original/ into an empty directory and run python run.py --final there with the same environment. Never select another model using that result. Compare MAEs within 0.000001 against worksheet-05.csv. The workbook and slides are static snapshots.

## Sources and review

CareerSwami supplied the generator, split and forms in original/. The workbook, worksheet CSVs and brief were reconstructed from the screenshots and PDF because the ZIP omitted them. ChatGPT wrote the analysis and documentation and ran generation, validation, invalid-input checks and final scoring. Independent student review is pending. Record your own checks before sharing.
