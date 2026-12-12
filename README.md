# CleverQuery

Project a string from each NDJSON record with a JSON Pointer or compact each document into a single line. Output stays in input order.

## Try it

Install [CleverLang 0.2.3](https://github.com/cleverlang/cleverlang/releases/tag/v0.2.3) and [clever-pkg](https://github.com/cleverlang/clever-pkg) and Clang. Run from the project root. Set `CLEVER` to the compiler executable if it is outside your PATH.

```sh
clever-pkg fetch
sh build.sh
printf '%s\n' '{ "user": { "name": "Jo" }, "team": "red" }' > people.ndjson
./out/cleverquery people.ndjson /user/name
# Jo
./out/cleverquery people.ndjson /team
# red
./out/cleverquery people.ndjson format
# {"user":{"name":"Jo"},"team":"red"}

python3 test.py
```

## Input contract

```
cleverquery FILE [POINTER | format]
```

* Supply a stable, mappable file in the working directory or a subdirectory. Standard input and pipes are unsupported.
* Each nonempty line contains a complete UTF-8 JSON value with unique object keys. Empty LF lines are skipped. The final LF is optional. The record limit is 4 MiB excluding LF, including a trailing CR if present.
* The default pointer is `/user/name`. Use [JSON Pointer](https://www.rfc-editor.org/rfc/rfc6901) escapes `~1` for a slash and `~0` for a tilde. Every pointer must resolve to a string. Decoded strings are written raw followed by LF, so an embedded newline can produce multiple output lines.
* `format` parses each document and writes compact JSON. Numeric formatting and escape choices can differ from other serializers.
* Exit status 1 indicates missing input or a file mapping error. Status 4 indicates a processing failure, such as an invalid document, unsupported value, missing pointer or oversized record. Earlier output may already have been written.

## How it works

CleverQuery maps the input, processes windows of about 32 MiB and partitions each window into parallel ranges of about 512 KiB aligned to record boundaries. It parses each record into a tape and either follows a pointer or serializes the whole document. Per-worker scratch space and disjoint output buffers avoid concurrent writes to the same region. The caller retries larger rows with expanded scratch space and writes the completed batches in order.

This CLI supports these two operations only. Its comparisons with jq implementations measure equivalent file-processing commands, including process startup, with each tool's own scheduling policy.

The parser and serializer come from the public [json package](https://pkg.cleverlang.org/tarballs/json/json-0.2.0.tar.gz). The dependency is pinned by content hash in `clever.toml`.

## Registry install

With [clever-pkg](https://github.com/cleverlang/clever-pkg) and CleverLang 0.2.3 installed, run `clever-pkg install cleverquery`.

## Release measurements

| Task | CleverQuery | bjq 0.1.1 | Blood time / Clever time |
|---|---:|---:|---:|
| String projection | 6.736 ms | 16.487 ms | 2.448× |
| Compact JSON | 8.597 ms | 19.436 ms | 2.261× |

Apple M5 Max, macOS arm64, CleverLang 0.2.3, default repository build. Median of 16 alternating warm runs per executable. Wall time includes startup and output to the null device. Both commands use their own default scheduling unless labeled. Ratios above 1 favor Clever. Small differences can vary across runs.

[Inputs, commands and raw results](BENCHMARKS.md)

## License

[Apache 2.0 with LLVM Exceptions](LICENSE). See [NOTICE](NOTICE) for attribution.
