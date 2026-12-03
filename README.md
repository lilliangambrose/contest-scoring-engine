# Contest Scoring Engine

A Python program that takes judges’ scores from a CSV file and ranks the entries.

I chose a photography contest as the example because of my work with ATPI. The sample photo titles and scores are made up for testing.

## What it does

The program checks the scores before calculating results. It catches duplicate scores, missing judges when panels differ between entries, and scores outside the 0–10 range.

Entries with the same total share a place. For example, a tie for second gives ranks of 1, 2, 2, 4.

Results can be printed in Terminal or saved to a CSV file.

## Running it

You need Python 3.10 or newer. There’s nothing else to install.

From the project folder, run:

```bash
python3 scoring.py examples/scores.csv
```

To save the results:

```bash
python3 scoring.py examples/scores.csv --output results.csv
```

The output filename must be new—the program protects existing files from being overwritten.

## Sample results

| Place | Entry | Total | Average |
|---|---|---|---|
| 1 | Morning Light | 27.00 | 9.00 |
| 2 | City Rain | 25.00 | 8.33 |
| 2 | Quiet Roads | 25.00 | 8.33 |
| 4 | Blue Hour | 22.50 | 7.50 |

## How it works

Each CSV row contains an entry ID, title, judge ID, and score. The program groups the scores by entry, checks that the judge panels match, then adds the scores and sorts the totals.

I used Decimal to keep decimal scores exact. Averages are rounded for display, while rankings use the totals.

## Next steps

Add a list of expected judges so the program can catch a judge missing from the entire score sheet. After that, add support for separate contest categories.
