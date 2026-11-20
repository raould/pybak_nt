"""pybak server: Python 3 only, FastAPI."""

from __future__ import annotations

import fastapi as fa
import os
import json
import portapy_sdk as ppy
import pk_types as pk
import manifest_unmarshalled as mfu
import wanted_sync as ws
import server_util as su
import util
import bencode as benc
import metadata
import naming
import fspec

# ----------------------------------------
# config

config = './config.json'
if not os.path.exists(config):
    raise Exception('./config.json required')

with open(config, 'r') as f:
    json = json.load(f)

canonical = json['canonical']
print('canonical', canonical, type(canonical))
if not os.path.exists(canonical):
    raise Exception("./config.json: invalid 'canonical' path '%s'" % canonical)

browse = json['browse']
if not os.path.exists(browse):
    raise Exception("./config.json: invalid 'browse' path '%s'" % browse)

# ----------------------------------------

app = fa.FastAPI()

# ----------------------------------------


def update_metadata(canonical, entry, system_metadata, N):
    md = metadata.Metadata(canonical, entry['md5'], int(entry['length']), N)
    md.save_entry(entry, system_metadata)
    print(str(md))


def offset_wanted(canonical, entry, system_metadata):
    def calculate_offset(cpath, length):
        if not os.path.exists(cpath):
            return 0
        sofar = os.path.getsize(cpath)
        print('calculate_offset: sofar', sofar, length, cpath)
        if sofar < length:
            return sofar
        if sofar > length:
            ppy.prntlog(ppy.PPY_ERROR, 'ERROR: local file is bigger than the client\'s.')
            return -1
        return None
    md5 = entry['md5']
    length = int(entry['length'])
    cpath = su.canonical_path_for(canonical, fspec.FSpec(md5, length))
    offset_wanted = calculate_offset(cpath, length)
    print('offset_wanted', offset_wanted, md5)
    return offset_wanted


def wanted_for(canonical, manifest: mfu.ManifestUnmarshalled) -> ws.WantedSync:
    """Which of the manifest's files the server wants, and from which offset.
    todo:
    - look each md5_length up in the store: skip content that is complete,
    resume staged content from its size.
    - check and update archive metadata.
    - save manifest metadata for brose use.
    """
    wanted = ws.WantedSync()
    system_metadata = manifest.system_metadata
    for entry in manifest.entries:
        su.assertNotNoneFn(lambda: entry['md5'], 'md5')
        su.assertEqFn(lambda: len(entry['md5']), 32, '"md5" length')
        su.assertEqFn(
            lambda: type(entry['length']),
            type(0),
            'invalid type of length'
            )
        if entry['length'] < 0:
            raise Exception('invalid "length" %s' % str(entry))

        if len(entry['hex_path_list']) <= 0:
            raise Exception('invalid "hex_path_list" %s' % str(entry))

        N = naming.make_naming(entry['naming_kind'])

        update_metadata(canonical, entry, manifest.system_metadata, N)
        offset = offset_wanted(canonical, entry, manifest.system_metadata)
        if (offset is not None):
            wanted.add_file(fspec.FSpec(entry['md5'], entry['length']), pk.PkOffset(offset))
    return wanted

def save_chunk(canonical, headers, chunk):
    # 1) find the file based on the {md5}_{length}
    md5 = headers['md5']
    length = int(headers['length'])
    offset = int(headers['offset'])
    cpath = su.canonical_path_for(canonical, fspec.FSpec(md5, length))
    lenchunk = len(chunk)
    print('save_chunk', md5, length, f'@{offset}', f'+{lenchunk}', cpath)
    fp, lensofar = su.open_canonical(cpath)
    assert lensofar == offset, ('%s %s %s' % (cpath, lensofar, offset))
    assert lensofar + lenchunk <= length, ('%s %s %s' % (cpath, lensofar+lenchunk, length))
    # 2) append the given chunk bytes.
    fp.seek(offset)
    fp.write(chunk)
    fp.flush()
    fp.close()
    if lensofar + lenchunk == length:
        with open(cpath, 'rb') as fp:
            final_md5, final_length = util.md5_and_length(fp)
        su.assertEq(length, final_length, cpath)
        su.assertEq(md5, final_md5, cpath)

#----------------------------------------

def error_response(message: str, status_code: int) -> fa.Response:
    body = {'error': message.encode('ascii', 'replace')}
    return bencode_response(body, status_code)

#----------------------------------------

@app.post("/query")
async def post_sync(request: fa.Request) -> fa.Response:
    print("/query")
    body = await request.body()
    try:
        manifest = mfu.ManifestUnmarshalled(body)
        wanted = wanted_for(canonical, manifest)
    except (ValueError, TypeError, KeyError) as e:
        ppy.prntlog(ppy.PPY_ERROR, ppy.current_exception())
        return error_response('error', 400)
    return fa.Response(content=wanted.marshall(), media_type=benc.BENCODE)


@app.post("/sync")
async def post_sync(request: fa.Request) -> fa.Response:
    # todo: error handling
    # todo: get metadata from xheaders???
    print("/sync")
    headers = dict(request.headers)
    chunk = await request.body()
    print("chunk", len(chunk))
    ok = save_chunk(canonical, headers, chunk)
    return fa.Response()
