"""Launch upstream Harbor with a short local cache path for Windows extraction limits."""
import sys
import os
import builtins
import io
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
# Scope Windows long-path support to this launcher. Do not change machine policy,
# package contents, task files or verifiers. Docker still receives ordinary short task roots.
def long_path(path):
    if isinstance(path,(str,os.PathLike)):
        value=os.path.abspath(os.fspath(path))
        if len(value)>=248 and not value.startswith('\\\\?\\'):
            return '\\\\?\\'+value
    return path
def wrap(function):
    def call(path,*a,**kw):return function(long_path(path),*a,**kw)
    return call
def wrap2(function):
    def call(src,dst,*a,**kw):return function(long_path(src),long_path(dst),*a,**kw)
    return call
if os.name=='nt':
    import harbor.constants as constants
    cache=Path('C:/av2-harbor-cache')
    cache.mkdir(exist_ok=True)
    constants.CACHE_DIR=cache
    constants.TASK_CACHE_DIR=cache/'tasks'
    constants.PACKAGE_CACHE_DIR=cache/'tasks/packages'
    constants.DATASET_CACHE_DIR=cache/'datasets'
    constants.NOTIFICATIONS_PATH=cache/'notifications.json'
    builtins.open=wrap(builtins.open)
    io.open=wrap(io.open)
    os.stat=wrap(os.stat)
    # E-051 amendment 5: artifact/verifier extraction (tarfile, shutil) also creates
    # directories and sets attributes on long paths. Same prefix rule, more entry points.
    for _name in ['lstat','mkdir','rmdir','chmod','utime','unlink','remove','listdir','scandir','open']:
        setattr(os,_name,wrap(getattr(os,_name)))
    for _name in ['rename','replace','link','symlink']:
        setattr(os,_name,wrap2(getattr(os,_name)))
    for _name in ['exists','lexists','isfile','isdir','islink','getsize','getmtime']:
        setattr(os.path,_name,wrap(getattr(os.path,_name)))
    import tarfile
    tarfile.bltn_open=wrap(tarfile.bltn_open)
from harbor.cli.main import app
app()
