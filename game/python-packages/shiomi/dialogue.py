"""保留引擎用于逐字、自动前进和回滚的原文，只在排版时选择主语言。"""
from renpy.text.text import Text


class DialogueLine(Text):
    def __init__(self, raw, visible, **properties):
        self.visible_line = visible
        properties["substitute"] = False
        super().__init__(raw, **properties)

    def tokenize(self, parts):
        if parts and self.text and parts[0] == self.text[0]:
            # 后续元素是引擎附加的等待图标等，原样保留。
            parts = [self.visible_line] + list(parts[1:])
        return super().tokenize(parts)
