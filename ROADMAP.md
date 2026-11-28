# Roadmap

## Next
- **Mouse input in scripted runs**: Unity 2018 reads mouse buttons through raw
  input, which scripted input doesn't drive yet; only the keyboard is scripted.

## Later
- **Campaign 2 raids and encounters in the QoL mod** (`Map.EncountersConst` in
  `mode_campaign2`): easy to add to `PatchSettings`, left out until the trade-offs
  of the Campaign 2 map are understood ([docs/qol.md](docs/qol.md)).

## Out of scope
- Shipping Despotism 3k's files or anything generated from them (lifted C, the
  built `mono-2.0-bdwgc.dll`, decompiled source): you build from your own copy.
- Test runs against your real profile: tests go through `tools/run.sh` only.
