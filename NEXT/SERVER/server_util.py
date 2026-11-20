import os
import fspec
import metadata as md

CHECKSUM_SPLIT_LENGTH = 2

#----------------------------------------

def logged(fn): # decorator @server_util.logged
    def wrapper(*args, **kwargs):
        try:
            print('enter', fn.__name__, args, kwargs)
            res = fn(*args, **kwargs)
            print('return', fn.__name__, res)
            return res
        except:
            print('fail', fn.__name__)
            raise
    return wrapper

#----------------------------------------

def get_data_path_list(checksum):
    if len(checksum) != 32:
        raise Exception("invalid checksum length")
    mids = []
    for i in range(0, len(checksum), CHECKSUM_SPLIT_LENGTH):
        mids.append(checksum[i: i+CHECKSUM_SPLIT_LENGTH])
    return mids


def canonical_path_for(croot, fspec):
    filename = '%s_%s' % (fspec.md5, fspec.length)
    p = os.path.join(*get_data_path_list(fspec.md5))
    cpl = os.path.join(croot, p, filename)
    return cpl


def metadata_filename_for(cpath):
    return '%s.%s' % (cpath, md.METADATA_JSON_EXT)

#----------------------------------------

def open_canonical(cpath):
    if not os.path.exists(os.path.dirname(cpath)):
        raise Exception('missing path to %s' % cpath)
    length = 0
    if os.path.exists(cpath):
        length = os.path.getsize(cpath)
    fp = open(cpath, 'wb')
    return (fp, length)

#----------------------------------------

def assertEq(a, b, msg=''):
    if a != b:
        raise Exception('assertion failed: %s (%s != %s) %s' % (msg, a, b, locals()))

def assertEqFn(fn, expected, msg):
    v = fn()
    if v != expected:
        raise Exception('assertion failed: %s (%s != %s)' % (msg, v, expected))

def assertNoneFn(fn, msg):
    v = fn()
    if v is not None:
        raise Exception('assertion failed: %s (%s was not None)' % (msg, v))

def assertNotNoneFn(fn, msg):
    v = fn()
    if v is None:
        raise Exception('assertion failed: %s (%s was None)' % (msg, v))

