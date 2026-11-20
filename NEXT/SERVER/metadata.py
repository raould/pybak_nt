import server_util as su
import util as u
import json
import os
import fspec

METADATA_JSON_EXT = 'mdj'
LATEST_VERSION = "v1" # must start with 'v' to distinguish from older versions!!! :-(

"""
Note: has to support saving older metadata files in a nested fashion.

{ hostname =>
 { path =>
  {
    system_metadata => { ... },
    is_exe => 0 or 1,
    m_time => seconds_since_epoch,
    c_time => seconds_since_epoch,
    // ..and other stat data.
    // (we store stats of the target file, not any symlinks.)
  }
 }
}
"""

class Metadata():
    def __init__(self, croot, md5, length, N):
        self.croot = croot
        self.md5 = md5
        self.length = length
        self.N = N
        self.mdj = { 'ver': LATEST_VERSION }
        cpath = su.canonical_path_for(
            self.croot, fspec.FSpec(self.md5, self.length)
            )
        self.mpath = su.metadata_filename_for(cpath)

    def save_entry(self, entry, system_metadata):
        self.load_json()

        # the hostname might not be unique,
        # so do not store any data at the hostname level.
        # insted it must be per-file.
        hn = system_metadata['hostname']
        if hn is None:
            hn = '[unknown]'

        hnd = u.ensure_kv(self.mdj, hn, {})

        hex_path = '/'.join(entry['hex_path_list'])
        hpd = u.ensure_kv(hnd, hex_path, {})
        for ek in entry:
            hpd[ek] = entry[ek]

        smd = u.ensure_kv(hpd, 'system_metadata', {})
        for sk in system_metadata:
            smd[sk] = system_metadata[sk]

        tmp_path = self.save_json(isTmp=True)
        os.rename(tmp_path, self.mpath)

    def load_json(self):
        if not os.path.exists(self.mpath):
            return
        with open(self.mpath, mode='r', encoding='utf-8') as md:
            mdj = json.load(md)
            pv = u.ihp(mdj, 'version') # old style.
            nv = u.ihp(mdj, 'ver') # new style :-(
            if pv is not None:
                self.mdj['prev'] = mdj
                self['ver'] = LATEST_VERSION
            elif nv is not None and nv == LATEST_VERSION:
                self.mdj = mdj
            elif nv is not None and nv != LATEST_VERSION:
                raise Exception('TODO: implement migration for %s' % self.mpath)
            else: # i.e. nv is None
                raise Exception('invalid metadata file for %s' % self.mpath)

    def save_json(self, **kwargs):
        path = self.mpath
        if kwargs['isTmp'] == True:
            path = '%s.tmp' % self.mpath
        if not os.path.exists(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        with open(path, mode='w', encoding='utf-8') as md:
            json.dump(self.mdj, md, indent=2)
        return path
        
