import os
import fspec

CHECKSUM_SLIT_LENGTH = 2
METADATA_JSON_EXT = 'mdj2' # yet another new version of metadata.


def logged(fn):
    def wrapper(*args, **kwargs):
        try:
            print('enter', fn.__name__, args, kwargs)
            res = fn(*args, **kwargs)
            print('return', fn.__name__, res)
        except:
            print('fail', fn.__name__)
            raise
    return wrapper


def get_data_path_list(checksum):
    if len(checksum) != 32:
        raise Exception("invalid checksum length")
    mids = []
    for i in range(0, len(checksum), CHECKSUM_SLIT_LENGTH):
        mids.append(checksum[i: i+CHECKSUM_SLIT_LENGTH])
    return mids


def canonical_path_for(croot, fspec):
    filename = '%s_%s' % (fspec.md5, fspec.length)
    p = os.path.join(*get_data_path_list(fspec.md5))
    cpl = os.path.join(croot, p, filename)
    return cpl


def metadata_filename_for(cpath):
    return '%s.%s' % (cpath, METADATA_JSON_EXT)


def assertEq(fn, expected, msg):
    v = fn()
    if v != expected:
        raise Exception('assertion failed: %s (%s != %s)' % (msg, v, expected))

def assertNone(fn, msg):
    v = fn()
    if v is not None:
        raise Exception('assertion failed: %s (%s was not None)' % (msg, v))

def assertNotNone(fn, msg):
    v = fn()
    if v is None:
        raise Exception('assertion failed: %s (%s was None)' % (msg, v))
    
