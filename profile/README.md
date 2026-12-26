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

df = pd.read_csv("checkins.csv")  # columns: uid, datetime, lat, lng
radius_of_gyration(df)            # one row per person, in km
```

The [documentation](https://fastkit-mobility.github.io/fastmob/learn/) has full examples.

## Performance

<p align="center">
  <img src="benchmark.png" alt="Fastkit-Mobility is 84 times faster than scikit-mobility, the geometric mean of 11 operations (31 to 186 times), with fastmob 0.3.4 and pandas on one thread, unsorted input, Intel Xeon Silver 4316" width="800">
</p>

These are our own measurements of our own library. The
[protocol, code and results](https://github.com/Fastkit-Mobility/fastmob_benchmarks) are public so you can check them.

## Repositories

| Repository | What it is |
|---|---|
| [fastmob](https://github.com/Fastkit-Mobility/fastmob) | The Python library. Start here. |
| [fastmob-vis](https://github.com/Fastkit-Mobility/fastmob-vis) | Interactive ECharts plots and maps for fastmob results |
| [fastmob-core](https://github.com/Fastkit-Mobility/fastmob-core) | Rust compute kernels behind fastmob |
| [fastmob-rs](https://github.com/Fastkit-Mobility/fastmob-rs) | Rust API for Polars DataFrames |
| [fastmob_benchmarks](https://github.com/Fastkit-Mobility/fastmob_benchmarks) | Benchmark protocol, harness and published results |
