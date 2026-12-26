<p align="center">
  <img src="https://raw.githubusercontent.com/Fastkit-Mobility/fastmob/main/docs/src/assets/logo_filled.svg" alt="Fastkit-Mobility logo" width="280">
</p>

**Fast open-source tools for studying how people move.** Clean GPS traces, find stops and trips, measure travel
patterns and simulate mobility from pandas or Polars, with Rust doing the heavy computation.

## Try it

```bash
pip install fastmob pandas
```

```python
import pandas as pd
from fastmob import radius_of_gyration

df = pd.DataFrame({
    "uid": ["alice"] * 3 + ["bob"] * 3,
    "datetime": pd.to_datetime(["2020-01-01 08:00", "2020-01-01 09:00", "2020-01-01 10:00"] * 2),
    "lat": [41.9, 42.0, 42.1, 40.7, 40.8, 41.0],
    "lng": [12.5, 12.5, 12.6, -74.0, -74.0, -73.9],
})

print(radius_of_gyration(df))  # kilometres, one row per person
```

The [documentation](https://fastkit-mobility.github.io/fastmob/learn/) has full examples.

## Performance

Across 11 operations, fastmob was **84× faster than scikit-mobility** (geometric mean, range 31× to 186×): fastmob
0.3.4 with pandas, one thread, unsorted input, on an Intel Xeon Silver 4316. These are our own measurements of our
own library; the [protocol, code and results](https://github.com/Fastkit-Mobility/fastmob_benchmarks) are public so
you can check them.

## Repositories

| Repository | What it is |
|---|---|
| [fastmob](https://github.com/Fastkit-Mobility/fastmob) | The Python library. Start here. |
| [fastmob-vis](https://github.com/Fastkit-Mobility/fastmob-vis) | Interactive ECharts plots and maps for fastmob results |
| [fastmob-core](https://github.com/Fastkit-Mobility/fastmob-core) | Rust compute kernels behind fastmob |
| [fastmob-rs](https://github.com/Fastkit-Mobility/fastmob-rs) | Rust API for Polars DataFrames |
| [fastmob_benchmarks](https://github.com/Fastkit-Mobility/fastmob_benchmarks) | Benchmark protocol, harness and published results |
