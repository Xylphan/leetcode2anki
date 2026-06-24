import json
import re
import requests
import win32clipboard


# 获取剪贴板中从VSCode复制的HTML格式的代码并处理得到用于制卡的LeetCode题目编号、标题、描述、答案
def LeetCodeToAnkiNote():
    win32clipboard.OpenClipboard()
    try:  # 读取剪贴板中二进制字符流形式的HTML文本
        code = win32clipboard.GetClipboardData(win32clipboard.RegisterClipboardFormat('HTML Format'))
    except Exception:
        raise Exception('剪贴板内无HTML格式文本')
    finally:
        win32clipboard.CloseClipboard()
    code = code.decode(encoding='utf-8')  # 将二进制字符流解码为UTF-8字符串

    try:  # 获取代码开头信息中的题目编号
        problemId = int(re.search(r'@lc.+?id=(\d+)', code).group(1))
    except Exception:
        raise Exception('HTML内无题目元数据')
    codeHTML = re.search(  # 截去HTML头尾，只保留code=start所在<div>至code=end所在<div>之间的部分
        r'[\s\S]+?@lc code=start[\s\S]+?</div>([\s\S]+)<div>[\s\S]+?@lc code=end[\s\S]+',
        code,
    ).group(1)

    try:  # 读取与此.py文件在同一目录（而非运行目录）下的题目列表
        file = open(re.search(r'.+\\', __file__).group(0) + 'user_files\\problems.txt', 'r')
    except Exception:
        raise Exception('读取本地题目列表失败')
    problemList = file.readlines()
    file.close()
    titleSlug = problemList[problemId - 1][:-1]  # 根据题目编号在题目列表中找到对应的题目标头

    url = 'https://leetcode.cn/graphql/'  # 根据题目标头开始构造请求数据以获取题目描述
    headers = {'Content-Type': 'application/json'}
    data = json.dumps(
        {
            'query': '''
query questionTranslations($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionFrontendId
    translatedTitle
    translatedContent
  }
}
''',
            'variables': {'titleSlug': titleSlug},
        }
    )
    problem = requests.post(  # 向LeetCode的graphql接口发送POST请求并解析返回的json
        url=url,
        headers=headers,
        data=data,
    ).json()
    problem = problem['data']['question']  # 提取返回的json中的题目数据

    if int(problem['questionFrontendId']) == problemId:  # 检查本地题目列表与服务器端题目列表中的题目编号是否一致
        title = '%s. %s' % (problemId, problem['translatedTitle'])
        contentHTML = problem['translatedContent']
        return title, contentHTML, codeHTML
    else:  # 若题目编号不一致则说明服务器端题目列表有更新，提醒用户先更新本地题目列表
        raise Exception('本地题目编号与服务器题目编号不匹配\n请运行“LeetCode题目列表更新”并重试')


# 获取题目列表并更新用户文件中的problems.txt
def updateLocalProblemList():
    url = 'https://leetcode.com/api/problems/all/'
    problems = requests.get(  # 向LeetCode的题目列表查询接口发送GET请求并解析返回的json
        url=url,
    ).json()
    problemList = [None] * len(problems['stat_status_pairs'])  # 创建长度等于题目数组长度的列表
    for problem in problems['stat_status_pairs']:  # 提取题目标头并赋给问题编号对应列表下标项
        stat = problem['stat']
        problemList[stat['frontend_question_id'] - 1] = stat['question__title_slug']
    try:  # 更新与此.py文件在同一目录（而非运行目录）下的题目列表
        file = open(re.search(r'.+\\', __file__).group(0) + 'user_files\\problems.txt', 'w+')
        file.write('\n'.join(problemList))
    except Exception:
        raise Exception('写入本地题目列表失败')
    file.close()
