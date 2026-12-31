import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

from textual.app import App
from textual.content import Content
from textual.widgets import Static

from ecpcgrading.students import CommentsScreen


def _comment(author_name: str, text: str):
    return SimpleNamespace(
        created_at=datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc),
        author_name=author_name,
        comment=text,
    )


def test_comments_screen_preserves_square_brackets():
    feedback = "[Style]\nKeep [bold]literal[/bold] tags and [unclosed header."
    student_comment = _comment("Alice [TA]", "[Response]\nThanks!")
    other_comment = _comment("Grader", feedback)

    class TestApp(App):
        def on_mount(self) -> None:
            self.push_screen(
                CommentsScreen("Alice [TA]", [student_comment, other_comment])
            )

    async def run() -> list[tuple[Content, bool, bool]]:
        app = TestApp()
        async with app.run_test():
            widgets = list(app.screen.query(Static))
            return [
                (
                    widget.render(),
                    widget.has_class("author"),
                    widget.has_class("other"),
                )
                for widget in widgets
            ]

    rendered = asyncio.run(run())
    assert len(rendered) == 2

    author_content, is_author, is_other = rendered[0]
    assert is_author and not is_other
    assert "Alice [TA]" in author_content.plain
    assert author_content.plain.endswith("\n\n[Response]\nThanks!")
    assert author_content.spans

    grader_content, is_author, is_other = rendered[1]
    assert is_other and not is_author
    assert grader_content.plain.endswith(f"\n\n{feedback}")
    assert grader_content.spans
