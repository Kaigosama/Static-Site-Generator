from textnode import TextNode, TextType
from extract_markdown import extract_markdown_images, extract_markdown_links


def split_nodes_delimiter(old_nodes: list[TextNode], delimiter: str, text_type: TextType) -> list[TextNode]:
    new_nodes = []

    for old_node in old_nodes:
        if old_node.text_type != TextType.PLAIN:
            new_nodes.append(old_node)
            continue

        parts = old_node.text.split(delimiter)

        if len(parts) % 2 == 0:
            raise ValueError(
                f"Invalid markdown syntax: unmatched '{delimiter}' delimiter "
                f"in text: {old_node.text!r}"
            )

        split_nodes = []
        for i, part in enumerate(parts):
            if part == "":
                continue
            if i % 2 == 0:
                split_nodes.append(TextNode(part, TextType.PLAIN))
            else:
                split_nodes.append(TextNode(part, text_type))

        new_nodes.extend(split_nodes)

    return new_nodes


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []

    for old_node in old_nodes:
        if old_node.text_type != TextType.PLAIN:
            new_nodes.append(old_node)
            continue

        remaining_text = old_node.text
        images = extract_markdown_images(remaining_text)

        if not images:
            new_nodes.append(old_node)
            continue

        for alt_text, url in images:
            before, remaining_text = remaining_text.split(f"![{alt_text}]({url})", 1)
            if before != "":
                new_nodes.append(TextNode(before, TextType.PLAIN))
            new_nodes.append(TextNode(alt_text, TextType.IMAGE, url))

        if remaining_text != "":
            new_nodes.append(TextNode(remaining_text, TextType.PLAIN))

    return new_nodes


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []

    for old_node in old_nodes:
        if old_node.text_type != TextType.PLAIN:
            new_nodes.append(old_node)
            continue

        remaining_text = old_node.text
        links = extract_markdown_links(remaining_text)

        if not links:
            new_nodes.append(old_node)
            continue

        for anchor_text, url in links:
            before, remaining_text = remaining_text.split(f"[{anchor_text}]({url})", 1)
            if before != "":
                new_nodes.append(TextNode(before, TextType.PLAIN))
            new_nodes.append(TextNode(anchor_text, TextType.LINK, url))

        if remaining_text != "":
            new_nodes.append(TextNode(remaining_text, TextType.PLAIN))

    return new_nodes


def text_to_textnodes(text: str) -> list[TextNode]:
    nodes = [TextNode(text, TextType.PLAIN)]
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    return nodes
