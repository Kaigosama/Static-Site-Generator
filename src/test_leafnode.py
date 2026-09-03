import unittest
from leafnode import LeafNode


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_a_with_props(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
        self.assertEqual(
            node.to_html(),
            '<a href="https://www.google.com">Click me!</a>',
        )

    def test_leaf_to_html_no_tag(self):
        node = LeafNode(None, "Just raw text")
        self.assertEqual(node.to_html(), "Just raw text")

    def test_leaf_to_html_no_value_raises(self):
        node = LeafNode("p", None)
        with self.assertRaises(ValueError):
            node.to_html()

    def test_leaf_to_html_empty_string_value(self):
        # Empty string is a *valid* value — it's falsy but not None.
        node = LeafNode("p", "")
        self.assertEqual(node.to_html(), "<p></p>")

    def test_leaf_to_html_multiple_props(self):
        node = LeafNode(
            "a",
            "Click me!",
            {"href": "https://www.google.com", "target": "_blank"},
        )
        html = node.to_html()
        self.assertTrue(html.startswith("<a"))
        self.assertIn('href="https://www.google.com"', html)
        self.assertIn('target="_blank"', html)
        self.assertTrue(html.endswith(">Click me!</a>"))

    def test_repr(self):
        node = LeafNode("span", "text", {"class": "highlight"})
        self.assertEqual(
            repr(node),
            "LeafNode(span, text, {'class': 'highlight'})",
        )


if __name__ == "__main__":
    unittest.main()
