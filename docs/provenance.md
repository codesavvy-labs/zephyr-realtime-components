# Application provenance

Both applications entered this repository through local `git subtree add` imports without squashing. Each import commit has the original tip as its second parent. The original commits retain their original paths. To inspect earlier history, use the source SHA and a path relative to the original root.

| Original repository | Source commit | Destination | Import commit |
|---|---|---|---|
| zephyr-cpp-producer-consumer | `5aca47970b3e8239809d9dbcd3c4bc906b41fe4f` | `apps/producer-consumer` | `7951fbf5bb993612c4d90dbf4ff1859bac842bb8` |
| zephyr-cpp-reader-writer | `b786f12aac8d9832152342464c2bf53449f61f90` | `apps/reader-writer` | `f5b1a0dcece0e614a24663835a27296eddad53cb` |

## Reference baseline

The external Phase 0B report `~/projects/zephyr_phase0b_baseline.md` records passing pre-import runs on Zephyr `8e1681c1d83b6a441a064564e72ba3ab7f1df49f`, host C++17 and `native_sim/native/64`. The reader bypass simulator intentionally exits 1. The integration harness verifies that outcome. Phase 0C verified Git identity only. Simulation does not establish hardware timing guarantees.

## Future CI

The preserved `apps/producer-consumer/.github/workflows/zephyr-ci.yml` is nested outside the root workflow directory and will not run as repository CI. In a later phase, adapt its pinned checkout and Zephyr setup, read-only permissions, disabled credential persistence and timeouts into a root `.github/workflows/` workflow. Share workspace provisioning and set an absolute Zephyr base and host toolchain. Use independent jobs with fresh build directories. Run application commands from the corresponding app root.

- Producer — run `./tests/run_tests.sh` for both configurations, host unit cases and repeated simulations.
- Reader — build and run the default application and run `python -m unittest discover -s tests -v`. Let the harness judge both synchronized and bypass exits.

Compare results against Phase 0B before changing application behavior.

## Publication remains pending

Neither source supplied an explicit license. No license was chosen during import. Confirm ownership, contributor permissions, third-party terms and required notices before distribution. Review all reachable history, author and committer contact details, workflow references and any proposed evidence for disclosure risks before publishing.
