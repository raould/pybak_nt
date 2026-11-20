class FSpec:
    def __init__(self, md5, length):
        assert md5 is not None
        assert len(md5) == 32
        assert int(length) >= 0
        self.md5 = md5
        self.length = length

