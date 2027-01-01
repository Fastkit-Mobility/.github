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
  <img src="benchmark.png" alt="Mean runtime of Fastkit-Mobility and seven other mobility libraries on 40 operations, log scale, presorted input, fastmob 0.3.4 with pandas on one thread, Intel Xeon Silver 4316. Fastkit-Mobility is the fastest in every comparison shown." width="800">
</p>

These are our own measurements of our own library. The
[protocol, code and results](https://github.com/Fastkit-Mobility/fastmob_benchmarks) are public so you can check them.

## Repositories

| Repository | What it is |
|---|---|
| [fastmob](https://github.com/Fastkit-Mobility/fastmob) | The Python library, and the place to start. |
| [fastmob-vis](https://github.com/Fastkit-Mobility/fastmob-vis) | Interactive ECharts plots and maps for fastmob results |
| [fastmob-core](https://github.com/Fastkit-Mobility/fastmob-core) | Rust compute kernels behind fastmob |
| [fastmob-rs](https://github.com/Fastkit-Mobility/fastmob-rs) | Rust API for Polars DataFrames |
| [fastmob_benchmarks](https://github.com/Fastkit-Mobility/fastmob_benchmarks) | Benchmark protocol, harness and published results |
