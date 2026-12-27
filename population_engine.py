import hashlib, struct, zlib, re
from pathlib import Path
from animal_records import decode
def scan_file(path):
    p=Path(path)
    b=p.read_bytes()
    if len(b)<32 or b[:4]!=b'SAVE' or b[16:20]!=b'COMP':
        raise ValueError("Unsupported SAVE/COMP header")
    size=struct.unpack_from("<Q",b,8)[0]
    if size!=struct.unpack_from("<Q",b,24)[0] or size>64*1024*1024:
        raise ValueError("Invalid or unsupported payload size")
    obj=zlib.decompressobj()
    d=obj.decompress(b[32:],size+1)
    if len(d)!=size or not obj.eof or obj.unused_data:
        raise ValueError("Compressed payload length or stream mismatch")
    if d[5:8]!=b"FDA":
        # Actual marker is ADF in little-endian order, at bytes 6-8.
        if d[6:9]!=b"FDA": raise ValueError("Unknown payload format")
    row=dict(file=p.name, bytes=len(b), decoded=len(d), sha256=hashlib.sha256(d).hexdigest(), modified=p.stat().st_mtime)
    try: row["groups"]=decode(d)
    except (ValueError, KeyError, IndexError, struct.error) as e: row["record_error"]=str(e)
    return row
def scan_folder(folder):
    from detection import population_files
    rows=[]
    for p in population_files(folder):
        try: rows.append(scan_file(p))
        except Exception as e: rows.append(dict(file=p.name,error=str(e)))
    return rows
