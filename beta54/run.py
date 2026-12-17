import tempfile, sys, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from .full import job, jobs, require
from .tasks import run


def process(args):
    p, k, d, out = args
    with tempfile.TemporaryDirectory(dir=out) as stage:
        job((p, k, d, Path(stage)))
        return run((k, d, Path(stage), out))


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True)
    data = json.loads(Path("beta51/results/events.json").read_text())
    batch = [(p, k, data[k], out) for p, k, *_ in jobs(root)]
    require(len(batch) == len(data) == 201, "inventory")
    with ProcessPoolExecutor(4) as pool:
        for i, k in enumerate(pool.map(process, batch), 1):
            print(i, k[:8], flush=True)
