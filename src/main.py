from textnode import TextType, TextNode

def main():
    sample = TextNode("text text", TextType.BOLD, "https://www.boot.dev")
    print(sample)

if __name__ == "__main__":
    main()
