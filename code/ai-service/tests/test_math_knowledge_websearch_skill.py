from app.skills.math_knowledge_websearch import MathKnowledgeWebSearchSkill


def test_math_knowledge_markdown_contains_required_sections():
    skill = MathKnowledgeWebSearchSkill()
    markdown = skill._build_markdown(
        knowledge_point="一元二次方程",
        concept_data={"answer": "一元二次方程是只含一个未知数且最高次数为 2 的整式方程。", "results": []},
        video_data={"results": [{"title": "一元二次方程讲解", "url": "https://www.bilibili.com", "content": "视频讲解"}]},
        exercise_data={"answer": "练习配方法、公式法和因式分解法。", "results": []},
    )

    assert "# 一元二次方程 知识点学习文档" in markdown
    assert "## 2. 概念" in markdown
    assert "## 4. 视频推荐" in markdown
    assert "## 5. 题目" in markdown
