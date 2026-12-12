# CleverQuery benchmarks

| Task | CleverQuery | bjq 0.1.1 | Blood time / Clever time |
|---|---:|---:|---:|
| String projection | 6.736 ms | 16.487 ms | 2.448× |
| Compact JSON | 8.597 ms | 19.436 ms | 2.261× |

Apple M5 Max, macOS arm64, CleverLang 0.2.3, default repository build. Median of 16 alternating warm runs per executable. Wall time includes startup and output to the null device. Both commands use their own default scheduling unless labeled. Ratios above 1 favor Clever. Small differences can vary across runs.

The input has 150,000 generated NDJSON records. Projection reads `.user.name`. Formatting parses and compacts each record. Both checks compare every output byte. This comparison covers two fixed operations only.

Build the default executable as described in the README. Install bjq 0.1.1 on PATH and run the following from the checkout with Python 3. The harness checks output before timing and writes a fresh results file.

```sh
python3 benchmark.py ./out/cleverquery bjq
```

[Recorded samples in milliseconds](benchmarks/samples.json). In each pair of arrays the first belongs to CleverQuery and the second to bjq 0.1.1.
