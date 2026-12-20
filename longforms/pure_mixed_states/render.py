import sys,concurrent.futures,subprocess
def launch(ids):
 subprocess.run([sys.executable,'-c','import film;[film.export(i) for i in '+repr(ids)+']'],check=True)
ids=list(map(int,sys.argv[1:]))
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(launch,[ids[i::3] for i in range(3)]))
