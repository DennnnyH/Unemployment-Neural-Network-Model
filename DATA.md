# Data columns

`data/quarterly_features.csv` has one row per quarter. The `date` column is the quarter-end date for quarter t. Weekly and monthly series are averaged inside the quarter before any change is calculated. A lag suffix `_l1` through `_l4` is that change in quarter t−1 through t−4. The row for quarter t does not contain the change during quarter t.

The target is the unemployment rate in quarter t+1. Rows that would need a quarter before the raw data, or a next quarter that has not been released, are dropped.

In plain terms, each row describes what was already known at the end of a quarter. The last column is the unemployment rate in the following quarter, which is what the model is trying to predict. A log change of 0.05 is about a 5 percent increase. A positive unemployment, claims, or credit-spread change means conditions got worse. A positive payroll, GDP, or stock-market change means those measures grew.

## Levels at quarter t

These three columns describe where the economy is in quarter t.

- `unrate` is the share of people who want a job and do not have one. A value of 4.1 means 4.1 percent.
- `slope` compares the 10-year Treasury interest rate with the 3-month Treasury rate. A positive number means long-term borrowing costs more than short-term borrowing. A negative number means the yield curve is inverted, which has often come before recessions.
- `credit_spread` is the extra yield investors demand to lend to medium-quality companies instead of to the US government. A wider spread means lenders are more worried about defaults.

| Column | Definition | Source | Unit |
|---|---|---|---|
| `date` | Quarter-end date for quarter t | — | date |
| `unrate` | Civilian unemployment rate, seasonally adjusted, averaged over the three months of quarter t | FRED `UNRATE` | percent |
| `slope` | 10-year Treasury yield minus the 3-month Treasury bill rate, both averaged over quarter t | FRED `GS10` − `TB3MS` | percentage points |
| `credit_spread` | Moody's seasoned Baa corporate bond yield minus the 10-year Treasury yield, both averaged over quarter t | FRED `BAA` − `GS10` | percentage points |

## Change in the unemployment rate

How many percentage points the unemployment rate rose or fell. Positive means unemployment got worse. `_l1` is last quarter, `_l2` is the quarter before that, and so on back four quarters. The change during the current quarter is not included.

Absolute change, in percentage points: unemployment rate in quarter t−k minus the rate in quarter t−k−1.

| Column | Quarter of the change |
|---|---|
| `unrate_change_l1` | t−1 |
| `unrate_change_l2` | t−2 |
| `unrate_change_l3` | t−3 |
| `unrate_change_l4` | t−4 |

## Log change in initial claims

The percent change in new unemployment-insurance filings. Rising claims mean more people are newly out of work.

Natural log change of the quarterly average of weekly initial jobless claims, seasonally adjusted (FRED `ICSA`). For a quarter s this is ln(claims_s) − ln(claims_s−1).

| Column | Quarter of the change |
|---|---|
| `claims_log_change_l1` | t−1 |
| `claims_log_change_l2` | t−2 |
| `claims_log_change_l3` | t−3 |
| `claims_log_change_l4` | t−4 |

## Log change in payrolls

The percent change in the number of jobs on employer payrolls. Positive means employment grew.

Natural log change of the quarterly average of total nonfarm payroll employment, seasonally adjusted (FRED `PAYEMS`). For a quarter s this is ln(payroll_s) − ln(payroll_s−1).

| Column | Quarter of the change |
|---|---|
| `payroll_log_change_l1` | t−1 |
| `payroll_log_change_l2` | t−2 |
| `payroll_log_change_l3` | t−3 |
| `payroll_log_change_l4` | t−4 |

## Change in the yield-curve slope

How many percentage points the gap between the 10-year and 3-month Treasury rates rose or fell.

Absolute change in `slope`, in percentage points.

| Column | Quarter of the change |
|---|---|
| `slope_change_l1` | t−1 |
| `slope_change_l2` | t−2 |
| `slope_change_l3` | t−3 |
| `slope_change_l4` | t−4 |

## Log change in real GDP

The percent change in the inflation-adjusted size of the economy. Positive means the economy grew.

Natural log change of real gross domestic product, seasonally adjusted (FRED `GDPC1`). For a quarter s this is ln(GDP_s) − ln(GDP_s−1). GDP is already quarterly.

| Column | Quarter of the change |
|---|---|
| `gdp_log_change_l1` | t−1 |
| `gdp_log_change_l2` | t−2 |
| `gdp_log_change_l3` | t−3 |
| `gdp_log_change_l4` | t−4 |

## Change in the credit spread

How many percentage points the extra yield on corporate bonds rose or fell. Positive means lenders got more worried about defaults.

Absolute change in `credit_spread`, in percentage points.

| Column | Quarter of the change |
|---|---|
| `credit_spread_change_l1` | t−1 |
| `credit_spread_change_l2` | t−2 |
| `credit_spread_change_l3` | t−3 |
| `credit_spread_change_l4` | t−4 |

## Log change in the S&P 500

The percent change in the S&P 500. Positive means stock prices rose.

Natural log change of the quarterly average of the daily S&P 500 index (Yahoo Finance `^GSPC`). For a quarter s this is ln(S&P_s) − ln(S&P_s−1).

| Column | Quarter of the change |
|---|---|
| `spx_log_change_l1` | t−1 |
| `spx_log_change_l2` | t−2 |
| `spx_log_change_l3` | t−3 |
| `spx_log_change_l4` | t−4 |

## Target

`target_unrate` is the unemployment rate next quarter. It is the same kind of number as `unrate`, one quarter later. It is the answer the forecast is compared with, not an input.

| Column | Definition | Unit |
|---|---|---|
| `target_unrate` | Unemployment rate in quarter t+1, constructed the same way as `unrate` | percent |
