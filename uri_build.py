#!/usr/bin/env python3
"""URI builder and parser."""
import re

class URI:
    def __init__(self, scheme="", host="", port=None, path="", query=None, fragment="", userinfo=""):
        self.scheme = scheme; self.host = host; self.port = port
        self.path = path; self.query = query or {}; self.fragment = fragment
        self.userinfo = userinfo

    @classmethod
    def parse(cls, uri_string):
        m = re.match(r'^(?:([a-zA-Z][a-zA-Z0-9+\-.]*):)?(?://(?:([^@]+)@)?([^:/?#]*)(?::(\d+))?)?([^?#]*)(?:\?([^#]*))?(?:#(.*))?$', uri_string)
        if not m: raise ValueError(f"Invalid URI: {uri_string}")
        scheme, userinfo, host, port, path, query_str, fragment = m.groups()
        query = {}
        if query_str:
            for pair in query_str.split("&"):
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    query[_decode(k)] = _decode(v)
                else:
                    query[_decode(pair)] = ""
        return cls(scheme=scheme or "", host=host or "", port=int(port) if port else None,
                   path=path or "", query=query, fragment=fragment or "", userinfo=userinfo or "")

    def build(self):
        result = ""
        if self.scheme: result += f"{self.scheme}:"
        if self.host:
            result += "//"
            if self.userinfo: result += f"{self.userinfo}@"
            result += self.host
            if self.port: result += f":{self.port}"
        result += self.path
        if self.query:
            pairs = [f"{_encode(k)}={_encode(v)}" for k, v in self.query.items()]
            result += "?" + "&".join(pairs)
        if self.fragment: result += f"#{self.fragment}"
        return result

    def with_query(self, **kwargs):
        new_query = {**self.query, **kwargs}
        return URI(self.scheme, self.host, self.port, self.path, new_query, self.fragment, self.userinfo)

def _encode(s):
    safe = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.~")
    return "".join(c if c in safe else f"%{ord(c):02X}" for c in str(s))

def _decode(s):
    result = []; i = 0
    while i < len(s):
        if s[i] == "%" and i + 2 < len(s):
            result.append(chr(int(s[i+1:i+3], 16))); i += 3
        elif s[i] == "+": result.append(" "); i += 1
        else: result.append(s[i]); i += 1
    return "".join(result)

if __name__ == "__main__":
    uri = URI.parse("https://user:pass@example.com:8080/path?q=test#frag")
    print(f"Scheme: {uri.scheme}, Host: {uri.host}, Port: {uri.port}")
    print(f"Path: {uri.path}, Query: {uri.query}, Fragment: {uri.fragment}")

def test():
    uri = URI.parse("https://example.com:8080/api/v1?key=value&foo=bar#section")
    assert uri.scheme == "https"
    assert uri.host == "example.com"
    assert uri.port == 8080
    assert uri.path == "/api/v1"
    assert uri.query == {"key": "value", "foo": "bar"}
    assert uri.fragment == "section"
    # Build
    built = uri.build()
    assert "https://" in built and "example.com:8080" in built
    # With query
    uri2 = uri.with_query(new="param")
    assert uri2.query["new"] == "param"
    assert uri2.query["key"] == "value"
    # Userinfo
    uri3 = URI.parse("ftp://admin@files.example.com/pub")
    assert uri3.userinfo == "admin"
    # Simple
    uri4 = URI.parse("http://localhost")
    assert uri4.host == "localhost"
    print("  uri_build: ALL TESTS PASSED")
