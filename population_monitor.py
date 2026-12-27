"""Read-only incremental scan, with stable metadata and retry on incomplete writes."""
from detection import population_files
from population_engine import scan_file

def snapshot(folder):
    if folder is None: return ()
    return tuple((p.name,p.stat().st_mtime_ns,p.stat().st_size) for p in population_files(folder))

class Monitor:
    def __init__(self): self.folder=None; self.cache={}; self.pending=None; self.last_sig=None
    def read(self,folder,force=False):
        if folder!=self.folder:
            self.folder=folder; self.cache={}; self.pending=None; self.last_sig=None
        sig=snapshot(folder)
        if not force and sig!=self.pending:
            self.pending=sig; return None
        self.pending=sig
        fresh={}; rows=[]
        for entry in sig:
            name=entry[0]; old=self.cache.get(name)
            if not force and old and old[0]==entry:
                row=old[1]
            else:
                try:
                    p=folder/name; row=scan_file(p)
                    st=p.stat()
                    if (name,st.st_mtime_ns,st.st_size)!=entry: raise ValueError('File changed during scan')
                    if 'record_error' in row: raise ValueError(row['record_error'])
                except Exception as e:
                    row={'file':name,'error':str(e)+' — waiting for readable save'}
            if 'sha256' in row: fresh[name]=(entry,row)
            rows.append(row)
        changed=sig!=self.last_sig or fresh!=self.cache or any('error' in r for r in rows)
        self.cache=fresh; self.last_sig=sig
        return rows if force or changed else None
