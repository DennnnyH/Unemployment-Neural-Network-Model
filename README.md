# Unemployment neural network

One-quarter-ahead forecast of the US unemployment rate. The model predicts the change from this quarter to the next, and the published forecast is the current rate plus that change.

## Data

`fetch_data.py` builds `data/quarterly_features.csv`. Raw series start in January 1967, which is the first month initial claims are available. The feature file starts in 1968 Q2 because each row needs four lags of the quarterly changes. Column definitions are in [DATA.md](DATA.md).

| Input | Source |
|---|---|
| Unemployment rate | FRED `UNRATE` |
| Initial claims | FRED `ICSA` |
| Nonfarm payrolls | FRED `PAYEMS` |
| Yield-curve slope, 10-year minus 3-month | FRED `GS10` − `TB3MS` |
| Real GDP | FRED `GDPC1` |
| Credit spread, Baa minus 10-year | FRED `BAA` − `GS10` |
| S&P 500 | Yahoo Finance `^GSPC` |

Put a FRED API key in `.env` as `FRED_API_KEY=...`. That file is gitignored.

```bash
pip install -r requirements.txt
python fetch_data.py
```

## Model

`unemployment_nn.ipynb` fits three forecasts on the same quarters and scores them on the last 40:

1. Random walk: next quarter's rate equals this quarter's rate.
2. Autoregression of the next rate on the current rate and the three previous rates.
3. A PyTorch network with one hidden layer of 8 ReLU units. Inputs are standardized on the training quarters. Adam minimizes mean squared error, and training stops when the loss on the latest 15 percent of the training quarters stops improving.

On this sample, widths other than 8 and networks with extra hidden layers had a higher holdout RMSE. The random walk remains close, because the unemployment rate is persistent and the 2020 spike dominates the holdout error.
