from beta3.diagnostics import *
rows=read(Path('beta2/results/tracks.csv'))
out=Path('../b3stress')
out.mkdir(exist_ok=True)
write_csv(out/'tracks.csv',rows)
stress(Path('../b3raw'),out)
