# Application provenance

Both applications entered this repository through local `git subtree add` imports without squashing. Each import commit has the original tip as its second parent. The original commits retain their original paths. To inspect earlier history, use the source SHA and a path relative to the original root.

| Original repository | Source commit | Destination | Import commit |
|---|---|---|---|
| zephyr-cpp-producer-consumer | `5aca47970b3e8239809d9dbcd3c4bc906b41fe4f` | `apps/producer-consumer` | `7951fbf5bb993612c4d90dbf4ff1859bac842bb8` |
| zephyr-cpp-reader-writer | `b786f12aac8d9832152342464c2bf53449f61f90` | `apps/reader-writer` | `f5b1a0dcece0e614a24663835a27296eddad53cb` |

## Reference baseline

The external Phase 0B report `~/projects/zephyr_phase0b_baseline.md` records passing pre-import runs on Zephyr `8e1681c1d83b6a441a064564e72ba3ab7f1df49f`, host C++17 and `native_sim/native/64`. The reader bypass simulator intentionally exits 1. The integration harness verifies that outcome. Phase 0C verified Git identity only. Simulation does not establish hardware timing guarantees.

## CI migration

Phase 0E replaced the nested workflow with [root CI](../.github/workflows/zephyr-ci.yml).
The imported version remains available via
`git show 668fac458b8030c07de7d2945b6c5c742639bcff:apps/producer-consumer/.github/workflows/zephyr-ci.yml`.
See [build and verification](verification.md) for the shared entry point.

## Licensing

The original repositories carried no explicit license at import. The project owner confirmed independent development of both applications and approved the [Apache License 2.0](../LICENSE) for this consolidated project. The historical review found no third-party notice in the imported material.

Zephyr, west modules, host tools and other external dependencies retain their own terms. Before distributing a bundle or firmware image, review the material actually included and retain applicable licenses and notices. Review commit contact details and logs before publishing.
