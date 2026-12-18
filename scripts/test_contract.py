"""Validate the public examples and cross-field rules without running extension code."""
import json
import re
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from catalog import SCHEMA, validate_manifest


class ContractTests(unittest.TestCase):
    def setUp(self):
        guide = (SCHEMA.parents[1] / "docs/extensions.md").read_text()
        self.examples = [json.loads(block) for block in re.findall(
            r"\x60{3}json\n(.*?)\n\x60{3}", guide, re.S)]
        self.request = Draft202012Validator(json.loads(SCHEMA.with_name("request.json").read_text()))
        self.response = Draft202012Validator(json.loads(SCHEMA.with_name("response.json").read_text()))

    def test_examples(self):
        manifests = [x for x in self.examples if "execution" in x]
        requests = [x for x in self.examples if "operation" in x]
        replies = [x for x in self.examples if "status" in x]
        self.assertTrue(manifests and requests and replies)
        for manifest in manifests:
            validate_manifest(manifest, "guide")
        for request in requests:
            self.request.validate(request)
        for event in replies:
            self.response.validate(event)

    def test_inheritance(self):
        base = next(x for x in self.examples if "execution" in x)
        base["input"] = {"types": ["file"], "minItems": 2}
        command = {"id": "copy", "name": "Copy", "output": {"destination": "clipboard"}}
        validate_manifest(dict(base, actions=[command]), "partial override")
        for patch in ({"input": {"maxItems": 1}}, {"timeout": 3601}, {"timeout": 0}):
            with self.assertRaises(ValueError):
                validate_manifest(dict(base, actions=[dict(command, **patch)]), "invalid override")
        with self.assertRaises(ValueError):
            validate_manifest(dict(base, output={"types": []}, actions=[command]), "no results")

    def test_bad_messages(self):
        request = next(x for x in self.examples if "operation" in x)
        self.assertFalse(self.request.is_valid(dict(request, items=[])))
        del request["paths"]["running"]
        self.assertFalse(self.request.is_valid(request))
        for event in ({"status": "success", "progress": 1}, {"status": "success", "items": None},
                      {"status": "progress", "progress": 2}, {"status": "error"},
                      {"status": "success", "items": [{"type": "file", "path": "relative"}]}):
            self.assertFalse(self.response.is_valid(event))


if __name__ == "__main__":
    unittest.main()
