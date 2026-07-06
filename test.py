# -*- coding: utf-8 -*-
import codecs
import io

import uao
from uao.b2u import b2u_table
from uao.u2b import u2b_table

uao.register_uao()

u = u"一小段中文測試♥一小段中文测试♥中国の短いテスト♥"
b = b"\xa4\x40\xa4\x70\xac\x71\xa4\xa4\xa4\xe5\xb4\xfa\xb8\xd5\x9d\xde\xa4\x40\xa4\x70\xac\x71\xa4\xa4\xa4\xe5\x84\xf2\x86\x49\x9d\xde\xa4\xa4\x83\xf6\xc7\x55\xb5\x75\xc6\xea\xc7\xc2\xc7\xb5\xc7\xc4\x9d\xde"

# basic roundtrip
assert u.encode("big5-uao") == b
assert b.decode("big5-uao") == u

# every table entry maps as declared
for char, big5 in u2b_table.items():
    assert char.encode("big5-uao") == big5
    big5.decode("big5-uao")  # must not raise
for key, char in b2u_table.items():
    raw = bytes((key >> 8, key & 0xFF)) if key > 0xFF else bytes((key,))
    assert raw.decode("big5-uao") == char

# UAO maps the single byte 0xFF to U+F8F8 (the generated table stores it as
# a zero-padded pair, which must be normalized)
assert u"".encode("big5-uao") == b"\xff"
assert b"\xff".decode("big5-uao") == u""

# codec protocol: the second return value is the amount of *input* consumed
codec = uao.Big5UAOCodec()
out, consumed = codec.encode(u)
assert (out, consumed) == (b, len(u))
out, consumed = codec.decode(b)
assert (out, consumed) == (u, len(b))

# bytearray/memoryview input
assert codec.decode(bytearray(b))[0] == u
assert codec.decode(memoryview(b))[0] == u

# U+0080 is not encodable (it used to leak through as UTF-8 b"\xc2\x80")
try:
    u"\x80".encode("big5-uao")
    raise AssertionError("U+0080 should not be encodable")
except UnicodeEncodeError:
    pass
assert u"\x7f".encode("big5-uao") == b"\x7f"

# encode error handlers
try:
    u"\U0001F600".encode("big5-uao")
    raise AssertionError("unmapped char should raise")
except UnicodeEncodeError:
    pass
assert u"測\U0001F600試".encode("big5-uao", "replace") == b"\xb4\xfa?\xb8\xd5"
assert u"\U0001F600".encode("big5-uao", "ignore") == b""
assert u"\U0001F600".encode("big5-uao", "xmlcharrefreplace") == b"&#128512;"

# decode error handlers (invalid bytes used to be silently mapped to chr())
try:
    b"\x80\x80".decode("big5-uao")
    raise AssertionError("invalid sequence should raise")
except UnicodeDecodeError:
    pass
assert b"\x80\x80".decode("big5-uao", "replace") == u"��"
assert b"\x80A".decode("big5-uao", "replace") == u"�A"
assert b"\x80\x80".decode("big5-uao", "ignore") == u""

# dangling lead byte at the end of input
try:
    b"\xa4".decode("big5-uao")
    raise AssertionError("incomplete sequence should raise")
except UnicodeDecodeError:
    pass
assert b"\xa4".decode("big5-uao", "replace") == u"�"

# decoding junk must not pollute the shared tables
b2u_size = len(b2u_table)
u2b_size = len(u2b_table)
b"\x80\x80A\x80".decode("big5-uao", "replace")
u"\U0001F600".encode("big5-uao", "replace")
assert len(b2u_table) == b2u_size
assert len(u2b_table) == u2b_size

# incremental decoder: multibyte sequences split across chunks
decoder = codecs.getincrementaldecoder("big5-uao")()
decoded = u"".join(decoder.decode(bytes((byte,))) for byte in b)
decoded += decoder.decode(b"", True)
assert decoded == u

# incremental decoder: dangling lead byte raises on final
decoder = codecs.getincrementaldecoder("big5-uao")()
assert decoder.decode(b"\xa4") == u""
try:
    decoder.decode(b"", True)
    raise AssertionError("incomplete sequence should raise on final")
except UnicodeDecodeError:
    pass

# incremental encoder
encoder = codecs.getincrementalencoder("big5-uao")()
assert b"".join(encoder.encode(c) for c in u) == b

# io.TextIOWrapper (open()) roundtrip
raw = io.BytesIO()
writer = io.TextIOWrapper(raw, encoding="big5-uao", newline="")
writer.write(u)
writer.flush()
assert raw.getvalue() == b
raw.seek(0)
reader = io.TextIOWrapper(raw, encoding="big5-uao", newline="")
assert reader.read() == u

# codecs.StreamReader with a tiny buffer to force split sequences
reader = codecs.getreader("big5-uao")(io.BytesIO(b))
assert u"".join(iter(lambda: reader.read(1), u"")) == u

print("All tests passed")
