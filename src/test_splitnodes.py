import unittest

from textnode import TextNode, TextType
from splitnodes import split_nodes_delimiter, split_nodes_image, split_nodes_link, text_to_textnodes


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_code_delimiter(self):
        node = TextNode("This is text with a `code block` word", TextType.PLAIN)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.PLAIN),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.PLAIN),
            ],
            new_nodes,
        )

    def test_bold_delimiter(self):
        node = TextNode("This is **bold** text", TextType.PLAIN)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(
            [
                TextNode("This is ", TextType.PLAIN),
                TextNode("bold", TextType.BOLD),
                TextNode(" text", TextType.PLAIN),
            ],
            new_nodes,
        )

    def test_italic_delimiter(self):
        node = TextNode("This is _italic_ text", TextType.PLAIN)
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertListEqual(
            [
                TextNode("This is ", TextType.PLAIN),
                TextNode("italic", TextType.ITALIC),
                TextNode(" text", TextType.PLAIN),
            ],
            new_nodes,
        )

    def test_multiple_delimiters_same_text(self):
        node = TextNode("`code1` and `code2`", TextType.PLAIN)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertListEqual(
            [
                TextNode("code1", TextType.CODE),
                TextNode(" and ", TextType.PLAIN),
                TextNode("code2", TextType.CODE),
            ],
            new_nodes,
        )

    def test_delimiter_at_start_and_end(self):
        node = TextNode("`code` at start and end `too`", TextType.PLAIN)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertListEqual(
            [
                TextNode("code", TextType.CODE),
                TextNode(" at start and end ", TextType.PLAIN),
                TextNode("too", TextType.CODE),
            ],
            new_nodes,
        )

    def test_non_text_node_passthrough(self):
        node = TextNode("already bold", TextType.BOLD)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual([node], new_nodes)

    def test_multiple_old_nodes(self):
        nodes = [
            TextNode("This is `code`", TextType.PLAIN),
            TextNode("already bold", TextType.BOLD),
            TextNode("more `code` here", TextType.PLAIN),
        ]
        new_nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
        self.assertListEqual(
            [
                TextNode("This is ", TextType.PLAIN),
                TextNode("code", TextType.CODE),
                TextNode("already bold", TextType.BOLD),
                TextNode("more ", TextType.PLAIN),
                TextNode("code", TextType.CODE),
                TextNode(" here", TextType.PLAIN),
            ],
            new_nodes,
        )

    def test_unmatched_delimiter_raises(self):
        node = TextNode("This has an `unmatched code delimiter", TextType.PLAIN)
        with self.assertRaises(ValueError):
            split_nodes_delimiter([node], "`", TextType.CODE)

    def test_no_delimiter_in_text(self):
        node = TextNode("Plain text, nothing special", TextType.PLAIN)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertListEqual([node], new_nodes)

    def test_chained_calls_for_multiple_types(self):
        node = TextNode("This is **bold** and _italic_ and `code`", TextType.PLAIN)
        nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
        nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
        self.assertListEqual(
            [
                TextNode("This is ", TextType.PLAIN),
                TextNode("bold", TextType.BOLD),
                TextNode(" and ", TextType.PLAIN),
                TextNode("italic", TextType.ITALIC),
                TextNode(" and ", TextType.PLAIN),
                TextNode("code", TextType.CODE),
            ],
            nodes,
        )

class TestSplitNodesImage(unittest.TestCase):
    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.PLAIN,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.PLAIN),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.PLAIN),
                TextNode("second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
            ],
            new_nodes,
        )

    def test_split_images_single(self):
        node = TextNode("![image](https://i.imgur.com/zjjcJKZ.png)", TextType.PLAIN)
        self.assertListEqual(
            [TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png")],
            split_nodes_image([node]),
        )

    def test_split_images_no_images(self):
        node = TextNode("This is plain text with no images.", TextType.PLAIN)
        self.assertListEqual([node], split_nodes_image([node]))

    def test_split_images_at_start(self):
        node = TextNode("![start](https://example.com/s.png) then text", TextType.PLAIN)
        self.assertListEqual(
            [
                TextNode("start", TextType.IMAGE, "https://example.com/s.png"),
                TextNode(" then text", TextType.PLAIN),
            ],
            split_nodes_image([node]),
        )

    def test_split_images_at_end(self):
        node = TextNode("text then ![end](https://example.com/e.png)", TextType.PLAIN)
        self.assertListEqual(
            [
                TextNode("text then ", TextType.PLAIN),
                TextNode("end", TextType.IMAGE, "https://example.com/e.png"),
            ],
            split_nodes_image([node]),
        )

    def test_split_images_adjacent_no_gap(self):
        node = TextNode(
            "![one](https://example.com/1.png)![two](https://example.com/2.png)",
            TextType.PLAIN,
        )
        self.assertListEqual(
            [
                TextNode("one", TextType.IMAGE, "https://example.com/1.png"),
                TextNode("two", TextType.IMAGE, "https://example.com/2.png"),
            ],
            split_nodes_image([node]),
        )

    def test_split_images_duplicate_markdown(self):
        # Same alt/url pair appears twice — checks maxsplit=1 peels off one
        # occurrence at a time instead of mangling both in one go.
        node = TextNode(
            "![x](https://example.com/x.png) middle ![x](https://example.com/x.png)",
            TextType.PLAIN,
        )
        self.assertListEqual(
            [
                TextNode("x", TextType.IMAGE, "https://example.com/x.png"),
                TextNode(" middle ", TextType.PLAIN),
                TextNode("x", TextType.IMAGE, "https://example.com/x.png"),
            ],
            split_nodes_image([node]),
        )

    def test_split_images_non_plain_node_passthrough(self):
        node = TextNode("already bold", TextType.BOLD)
        self.assertListEqual([node], split_nodes_image([node]))

    def test_split_images_ignores_plain_link(self):
        node = TextNode("A [link](https://example.com), no image here.", TextType.PLAIN)
        self.assertListEqual([node], split_nodes_image([node]))

    def test_split_images_empty_alt_text(self):
        node = TextNode("![](https://example.com/pic.png)", TextType.PLAIN)
        self.assertListEqual(
            [TextNode("", TextType.IMAGE, "https://example.com/pic.png")],
            split_nodes_image([node]),
        )

    def test_split_images_multiple_nodes_in_list(self):
        node1 = TextNode("![img1](https://example.com/1.png)", TextType.PLAIN)
        node2 = TextNode("no image here", TextType.PLAIN)
        node3 = TextNode("bold text", TextType.BOLD)
        self.assertListEqual(
            [
                TextNode("img1", TextType.IMAGE, "https://example.com/1.png"),
                TextNode("no image here", TextType.PLAIN),
                TextNode("bold text", TextType.BOLD),
            ],
            split_nodes_image([node1, node2, node3]),
        )

    def test_single_image(self):
        node = TextNode(
            "This is text with an ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg) image",
            TextType.PLAIN,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.PLAIN),
                TextNode("obi wan", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
                TextNode(" image", TextType.PLAIN),
            ],
            new_nodes,
        )

    def test_multiple_images(self):
        node = TextNode(
            "![first](https://a.com/1.png) and ![second](https://a.com/2.png)",
            TextType.PLAIN,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("first", TextType.IMAGE, "https://a.com/1.png"),
                TextNode(" and ", TextType.PLAIN),
                TextNode("second", TextType.IMAGE, "https://a.com/2.png"),
            ],
            new_nodes,
        )

    def test_no_image_passthrough(self):
        node = TextNode("Just plain text", TextType.PLAIN)
        self.assertListEqual([node], split_nodes_image([node]))

    def test_non_plain_passthrough(self):
        node = TextNode("already bold", TextType.BOLD)
        self.assertListEqual([node], split_nodes_image([node]))

    def test_image_with_empty_alt(self):
        node = TextNode("before ![](https://a.com/x.png) after", TextType.PLAIN)
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("before ", TextType.PLAIN),
                TextNode("", TextType.IMAGE, "https://a.com/x.png"),
                TextNode(" after", TextType.PLAIN),
            ],
            new_nodes,
        )


class TestSplitNodesLink(unittest.TestCase):
    def test_split_links(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.PLAIN,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is text with a link ", TextType.PLAIN),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.PLAIN),
                TextNode(
                    "to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"
                ),
            ],
            new_nodes,
        )

    def test_split_links_single(self):
        node = TextNode("[only link](https://example.com)", TextType.PLAIN)
        self.assertListEqual(
            [TextNode("only link", TextType.LINK, "https://example.com")],
            split_nodes_link([node]),
        )

    def test_split_links_no_links(self):
        node = TextNode("This is plain text with no links.", TextType.PLAIN)
        self.assertListEqual([node], split_nodes_link([node]))

    def test_split_links_ignores_images(self):
        # Regression test for the negative lookbehind in extract_markdown_links:
        # without it, this would incorrectly treat the image as a link.
        node = TextNode(
            "This has an ![image](https://example.com/img.png) but no real links",
            TextType.PLAIN,
        )
        self.assertListEqual([node], split_nodes_link([node]))

    def test_split_links_mixed_with_image(self):
        node = TextNode(
            "Here is ![an image](https://example.com/img.png) and [a link](https://example.com)",
            TextType.PLAIN,
        )
        self.assertListEqual(
            [
                TextNode(
                    "Here is ![an image](https://example.com/img.png) and ",
                    TextType.PLAIN,
                ),
                TextNode("a link", TextType.LINK, "https://example.com"),
            ],
            split_nodes_link([node]),
        )

    def test_split_links_at_start(self):
        node = TextNode("[start](https://example.com/start) then text", TextType.PLAIN)
        self.assertListEqual(
            [
                TextNode("start", TextType.LINK, "https://example.com/start"),
                TextNode(" then text", TextType.PLAIN),
            ],
            split_nodes_link([node]),
        )

    def test_split_links_at_end(self):
        node = TextNode("text then [end](https://example.com/end)", TextType.PLAIN)
        self.assertListEqual(
            [
                TextNode("text then ", TextType.PLAIN),
                TextNode("end", TextType.LINK, "https://example.com/end"),
            ],
            split_nodes_link([node]),
        )

    def test_split_links_adjacent_no_gap(self):
        node = TextNode(
            "[one](https://example.com/1)[two](https://example.com/2)",
            TextType.PLAIN,
        )
        self.assertListEqual(
            [
                TextNode("one", TextType.LINK, "https://example.com/1"),
                TextNode("two", TextType.LINK, "https://example.com/2"),
            ],
            split_nodes_link([node]),
        )

    def test_split_links_non_plain_node_passthrough(self):
        node = TextNode("already italic", TextType.ITALIC)
        self.assertListEqual([node], split_nodes_link([node]))

    def test_split_links_multiple_nodes_in_list(self):
        node1 = TextNode("[link1](https://example.com/1)", TextType.PLAIN)
        node2 = TextNode("no link here", TextType.PLAIN)
        node3 = TextNode("code snippet", TextType.CODE)
        self.assertListEqual(
            [
                TextNode("link1", TextType.LINK, "https://example.com/1"),
                TextNode("no link here", TextType.PLAIN),
                TextNode("code snippet", TextType.CODE),
            ],
            split_nodes_link([node1, node2, node3]),
        )

    def test_single_link(self):
        node = TextNode("This is a [link](https://boot.dev) here", TextType.PLAIN)
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is a ", TextType.PLAIN),
                TextNode("link", TextType.LINK, "https://boot.dev"),
                TextNode(" here", TextType.PLAIN),
            ],
            new_nodes,
        )

    def test_multiple_links(self):
        node = TextNode(
            "[boot dev](https://boot.dev) and [google](https://google.com)",
            TextType.PLAIN,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("boot dev", TextType.LINK, "https://boot.dev"),
                TextNode(" and ", TextType.PLAIN),
                TextNode("google", TextType.LINK, "https://google.com"),
            ],
            new_nodes,
        )

    def test_no_link_passthrough(self):
        node = TextNode("Just plain text", TextType.PLAIN)
        self.assertListEqual([node], split_nodes_link([node]))

    def test_link_ignores_images(self):
        # An image should never be mistaken for a link, even without
        # running split_nodes_image first.
        node = TextNode("![alt](https://a.com/img.png) plain text", TextType.PLAIN)
        self.assertListEqual([node], split_nodes_link([node]))

class TestTextToTextNodes(unittest.TestCase):
    def test_full_example(self):
        text = (
            "This is **text** with an _italic_ word and a `code block` and an "
            "![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a "
            "[link](https://boot.dev)"
        )
        self.assertListEqual(
            [
                TextNode("This is ", TextType.PLAIN),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.PLAIN),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.PLAIN),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.PLAIN),
                TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
                TextNode(" and a ", TextType.PLAIN),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
            text_to_textnodes(text),
        )

    def test_plain_text_only(self):
        self.assertListEqual(
            [TextNode("Just plain text, nothing special", TextType.PLAIN)],
            text_to_textnodes("Just plain text, nothing special"),
        )

    def test_code_span_protects_contents_from_bold(self):
        # Regression test for the ordering issue: if bold/italic ran
        # before code, this would incorrectly split the ** inside the
        # backticks instead of treating it as an opaque code span.
        text = "Here is `a **tricky** example`"
        self.assertListEqual(
            [
                TextNode("Here is ", TextType.PLAIN),
                TextNode("a **tricky** example", TextType.CODE),
            ],
            text_to_textnodes(text),
        )


if __name__ == "__main__":
    unittest.main()
