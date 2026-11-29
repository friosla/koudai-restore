"""Codec checks are regression fixtures, separate from original-client captures."""
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import proto_codec as codec


@pytest.mark.parametrize('payload', [b'', b'\n', '本地\n'.encode(), bytes(range(256))])
def test_roundtrip(payload):
    for key, sequence in [(0, 0), (261, 3), (65535, 4)]:
        request = codec.encode_http_request(payload, key, sequence)
        assert codec.decode_http_request(request, key, sequence) == payload
        assert codec.decode_http_response(codec.encode_http_response(payload, key), key) == payload
    state = 0
    for tag in (bytes(4), b'\xff\x02\x60\xff', b'ABCD'):
        request, next_state = codec.encode_socket_request(payload, tag, state)
        assert codec.decode_socket_request(request, state) == (tag, payload, next_state)
        state = next_state
        assert codec.decode_socket_response(codec.encode_socket_response(payload, tag)) == (tag, payload)


def test_headers_and_corruption():
    # Independent arithmetic: LE length 2 XOR 0xa5a5 = a7 a5,
    # 0x41 XOR a7 = e6, 0x0a XOR e6 = ec.
    assert codec.encode_socket_response(b'A\n', b'ABCD') == bytes.fromhex('41 42 43 44 a7 a5 e6 ec')
    with pytest.raises(ValueError):
        codec.decode_socket_response(b'ABCD\xa7\xa5\xe6')
    with pytest.raises(ValueError):
        codec.decode_http_request(b'\x01')
    assert codec.decode_socket_response(bytes(6)) == (bytes(4), b'')
