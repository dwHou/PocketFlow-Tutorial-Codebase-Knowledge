import unittest

from utils.parse_yaml import parse_yaml_response


class ParseYamlResponseTests(unittest.TestCase):
    def test_plain_and_fenced_formats_preserve_structure(self):
        content = '- name: 问候\n  file_indices: [0]\n'
        for response in (content, f'```yaml\n{content}```',
                         f'Explanation:\n```YML\n{content}```\nDone.',
                         f'```\n{content}```'):
            with self.subTest(response=response):
                self.assertEqual(parse_yaml_response(response),
                                 [{'name': '问候', 'file_indices': [0]}])

    def test_python_object_tags_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'invalid YAML'):
            parse_yaml_response('!!python/object/apply:os.system ["false"]')

    def test_invalid_or_oversized_input_is_rejected(self):
        for response in ('', None, 'x' * 2_000_001, '[unterminated'):
            with self.subTest(length=len(response) if isinstance(response, str) else None):
                with self.assertRaises(ValueError):
                    parse_yaml_response(response)


if __name__ == '__main__':
    unittest.main()
