from html.parser import HTMLParser


def find_hidden_input_values(html: str, name: str) -> list[str]:
    finder = _HiddenInputFinder(name)
    finder.feed(html)
    finder.close()
    return finder.values


class _HiddenInputFinder(HTMLParser):
    def __init__(self, name: str) -> None:
        super().__init__()
        self.name = name
        self.values: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if (
            tag == "input"
            and attributes.get("type") == "hidden"
            and attributes.get("name") == self.name
        ):
            self.values.append(attributes.get("value") or "")
