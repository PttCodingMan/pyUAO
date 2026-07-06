pyUAO
=====

.. image:: https://github.com/eight04/pyUAO/actions/workflows/test.yml/badge.svg
    :target: https://github.com/eight04/pyUAO/actions/workflows/test.yml
    
Big5-UAO table in pure Python.

純 Python 的 UAO (Unicode-At-On) encoder/decoder。

Installation
------------

::

  pip install uao

Usage
-----

.. code:: python

  from uao import register_uao
  register_uao() # register big5-uao as a builtin codecs
  print("无法被Big5編碼の字串♥".encode("big5-uao").decode("big5-uao"))

Once registered, the codec also works with file I/O:

.. code:: python

  with open("article.txt", encoding="big5-uao") as f:
      print(f.read())

Or use the standalone ``Big5UAOCodec`` class:

.. code:: python

  from uao import Big5UAOCodec
  uao = Big5UAOCodec()
  data, length = uao.encode("无法被Big5編碼の字串♥")
  text, length = uao.decode(data)
  print(text)

Changelog
---------

* 0.3.0 (Unreleased)

  - **Breaking: the decoder now respects the** ``errors`` **parameter.**
    Invalid byte sequences raise ``UnicodeDecodeError`` under the default
    ``strict`` mode instead of being silently mapped to ``chr(byte)``. Use
    ``errors="replace"`` or ``errors="ignore"`` for lenient decoding.
  - Fix: U+0080 was incorrectly encoded as the UTF-8 sequence ``b"\xc2\x80"``.
  - Fix: the single-byte mapping ``0xFF <-> U+F8F8`` was encoded as the
    invalid two-byte sequence ``b"\x00\xff"``.
  - Fix: ``Big5UAOCodec.encode``/``decode`` now return the number of input
    units consumed, as the codec protocol specifies, instead of the output
    length.
  - Fix: encoding/decoding no longer mutates the shared mapping tables.
  - Add: incremental and stream codec support. ``open(path, encoding="big5-uao")``
    now works.
  - Improve performance (~1.7x faster encode, ~2x faster decode).
  - Drop Python 2 support. Require Python 3.8+.

* 0.2.0 (Feb 22, 2021)

  - Add: support python 3.7~3.9.

* 0.1.1 (Jun 11, 2018)

  - Fix: remove a print statement.

* 0.1.0 (Jun 11, 2018)

  - First release.
