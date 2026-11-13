"""Reading a manifest: what the client sends to the server's /sync, one per directory."""

import portapy_sdk as ppy
# portapy_pragma ALLOW_MODULE
import pk_types as pk
# portapy_pragma ALLOW_MODULE
import util
# portapy_pragma ALLOW_MODULE
import naming
# portapy_pragma ALLOW_MODULE
import bencode as benc


class ManifestUnmarshalled:
    def __init__(self, data):
        # todo: use Naming?
        unmarsh = benc.bv_dict(benc.bdecode(data))
        self.system_metadata = unmarsh[util.MANIFEST_SYSTEM_METADATA_KEY]
        self.entries = []
        es = unmarsh[util.MANIFEST_ENTRIES_KEY]
        for e in es:
            self.entries.append(e)

    def get_name_kind(self):
        return self.system_metadata['name_kind']

    def get_system_metadata(self):
        return self.system_metadata

    def to_debug_str(self):
        return "'%s' %s" % (self.system_metadata, self.entries)
