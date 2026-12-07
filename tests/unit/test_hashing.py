from cortex_lattice.util.hashing import sha256_bytes


def test_sha256_known() -> None:
    # echo -n "abc" | sha256sum
    assert sha256_bytes(b"abc") == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )
