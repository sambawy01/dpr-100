# Desktop handoff · DPR-100

[Experiment history](docs/EXPERIMENTS.md) · [110 tests](docs/TESTS.md) · [Evidence](docs/EVIDENCE.md) · [Beta 5.1 findings](beta51/README.md) · [Forge companion](https://github.com/sambawy01/Voxa/tree/feat/dpr-beta5)

Open this branch in Codex on the desktop. The root legacy board is pinned to the original 108-card replay. For current research use beta51/results, never a mixture of v2 and v3 rows. Baselines are recorded in the branch history and checksum manifests. Preserve the 5.0 comparison until independent ratings are available.

## Colab from a local terminal

Use Python 3.12 or newer for the CLI. Use a separate virtual environment for audio work. With uv installed, run these in the checkout.

```sh
uv tool install google-colab-cli==0.8.1
python desktop_colab.py check
python desktop_colab.py link
```

The link command lists sessions and invokes Google OAuth if required. Use your Ultra account and complete any code exchange only at the terminal prompt. No GPU is allocated by link. If your Python command is python3 or py, substitute it. Alternatively use the companion Voxa launcher to install the pinned CLI into a local environment automatically.

When ready to spend compute units, with no other copy of the notebook running, run `python desktop_colab.py run --gpu T4`. The command creates a uniquely named VM, requests Drive access interactively, sends the verified notebook code and requests termination in a finally block. If a connection drops, use `colab sessions` and stop only that session with `colab stop -s NAME`. Resume by running the same command. Keep the terminal open. The script cannot guarantee VM shutdown on a power loss. Google permissions and quota are external dependencies.

[Browser alternative](https://colab.research.google.com/github/sambawy01/dpr-100/blob/v3/pilot/notebooks/DPR-100-Beta5.2-GPU.ipynb). Both entry points use My Drive → DPR-100 Beta 5.2 GPU results. Check PROGRESS.txt, timestamped logs and DPR52-events.jsonl.gz. Verify 201 unique recordings and 96 unique probes before analysis. The other notebooks in notebooks/ are historical or independent collection workflows. No live GPU results were bundled.

## Reproduce tests locally

Use Python 3.12, FFmpeg with ffprobe, Git and Node. From the DPR root on a POSIX shell with the Voxa branch in ../forge5 and a separate virtual environment activated, run the following. For a different Voxa path, adjust PYTHONPATH. On Windows use semicolons as the path separator or use WSL.

```sh
python -m pip install -r alpha/requirements.txt -r requirements.txt mido==1.3.3 soundfile==0.14.0 dawdreamer==0.9.0 essentia==2.1b6.dev1389 six==1.17.0
git clone https://github.com/ethanplusai/tempu.git ../tempu-audit
git -C ../tempu-audit checkout --detach 30b81185da39c87d1b498473236b59e3468a1276
export PYTHONPATH=".:tests:../forge5" TEMPU_ROOT=../tempu-audit OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest discover -s tests -v
python -m unittest -v groundtruth.test_lab beta5.test_engine beta51.test_grid beta52.test_mobile
python -m unittest discover -s ../forge5/tests -p test_forge_audit.py -v
python docs/register.py
sha256sum -c docs/evidence.sha256
```

This is the Linux test configuration. Some binary dependencies may require Linux or WSL. Full corpus regeneration separately requires the public release media, the licensed reference inventory, model weights and caches described in each version's README. Drive mount state, recordings, answer keys and provider credentials are excluded. New listening packets get new codes. Always use the original private key with the matching completed forms.
