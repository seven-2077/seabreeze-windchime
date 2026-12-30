"""根据角色中心分配舞台空间。兼容宽幅立绘的透明留白，表情变化不交换站位。"""
POSITIONS = {"left": .294, "midleft": .397, "center": .50, "midright": .603, "right": .706,
             "sprite_left": .32, "sprite_center": .5, "sprite_right": .68}


def layout(cast):
    order = sorted(cast, key=lambda who: POSITIONS.get(cast[who][0], .5))
    count = len(order)
    if not count:
        return {}
    marks = [POSITIONS.get(cast[who][0], .5) for who in order]
    scale = 1.0
    if count == 2:
        middle = sum(marks) / 2
        half = max(.155, (marks[1] - marks[0]) / 2)
        marks = [middle - half, middle + half]
    elif count == 3:
        marks = [.206, .5, .794]
    elif count == 4:
        marks, scale = [.135, .378, .622, .865], .97
    elif count >= 5:
        marks, scale = [(i + .5) / count for i in range(count)], .90
    return {who: (x, scale) for who, x in zip(order, marks)}
