from aqt import mw
from aqt.qt import QAction
from aqt.utils import showInfo, qconnect
from . import utils


def importLeetCode() -> None:
    try:  # 从剪贴板获取各字段值
        title, contentHTML, codeHTML = utils.LeetCodeToAnkiNote()
    except Exception as e:
        showInfo(str(e))
    else:  # 根据得到的各字段值新建笔记
        collection = mw.col
        model = collection.models.by_name('LeetCode')
        deck = collection.decks.by_name('LeetCode')
        note = collection.find_notes(title)
        if note:  # 若此题目对应题目的笔记已存在则更新笔记并设置到期时间
            note = collection.get_note(note[0])
            note.fields[1:] = [contentHTML, codeHTML]
            collection.update_note(note)
            collection.sched.set_due_date(collection.find_cards(title), '4')
            showInfo('已更新 ' + title)
        else:  # 若此题目对应题目的笔记不存在则新建笔记并设置到期时间
            note = collection.new_note(model)
            note.fields = [title, contentHTML, codeHTML]
            collection.add_note(note, deck['id'])
            collection.sched.set_due_date(collection.find_cards(title), '4')
            showInfo('已导入 ' + title)
        mw.reset()  # 刷新主界面


def updateProblemList() -> None:
    try:  # 更新problems.txt
        utils.updateLocalProblemList()
    except Exception as e:
        showInfo(str(e))
    else:
        showInfo('已更新题目列表')


actionImport = QAction('LeetCode题目代码导入', mw)  # 注册功能函数并链接至快捷键和菜单栏选项
qconnect(actionImport.triggered, importLeetCode)
actionImport.setShortcut('Shift+Alt+L')
mw.form.menuTools.addAction(actionImport)

actionUpdate = QAction('LeetCode题目列表更新', mw)
qconnect(actionUpdate.triggered, updateProblemList)
mw.form.menuTools.addAction(actionUpdate)
