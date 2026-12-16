"""Resume measurements after the feature cache has started filling."""
import sys
import time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
from .beats import inputs
from .extract import measure


def batch(folder,cache,out,jobs):
    out.mkdir(parents=True,exist_ok=True)
    todo=list(inputs(folder))
    failures=[]
    with ProcessPoolExecutor(jobs) as pool:
        while todo:
            ready=[]
            for row in todo.copy():
                _,sha,_=row
                if (out/(sha+'.json')).exists():
                    todo.remove(row)
                    continue
                src=cache/(sha+'.npz')
                if src.exists() and time.time()-src.stat().st_mtime>1:
                    ready.append(row)
                    todo.remove(row)
            futures={pool.submit(measure,(*a,cache,out)):a[1] for a in ready}
            for task in as_completed(futures):
                sha=futures[task]
                if task.exception():
                    failures.append(sha)
                    print('FAILED',sha,repr(task.exception()),flush=True)
                else:
                    print('OK',sha,flush=True)
            if not ready and todo:
                time.sleep(5)
    if failures:
        raise ValueError(failures)


if __name__=='__main__':
    batch(*map(Path,sys.argv[1:4]),int(sys.argv[4]))
