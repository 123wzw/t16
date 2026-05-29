import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.nlp import extract_keywords, LEGAL_SYNONYMS, TERM_VARIANTS


TEST_QUERIES = [
    "邻居打人造成轻伤怎么处理",
    "公司拖欠工资还把我开除了",
    "被人骗了投资理财五十万",
    "张三故意杀人未遂",
    "酒驾撞人逃逸",
    "加班不给加班费",
    "入室抢劫伤人",
    "被诬告陷害他人",
    "医疗事故误诊",
    "高空坠物砸伤人",
]


def test_nlp_enhancements():
    print("=" * 60)
    print("  NLP 分词增强验证 - 法律专业词典 + 同义词扩展")
    print("=" * 60)
    print(f"法律同义词映射数量:", len(LEGAL_SYNONYMS))
    print(f"术语变体数量:", len(TERM_VARIANTS))
    print()

    print("测试查询关键词提取:")
    print("-" * 60)
    for query in TEST_QUERIES:
        keywords = extract_keywords(query, top_k=10)
        print(f"\n查询: {query}")
        print(f"提取关键词: {keywords}")

    print("\n" + "=" * 60)
    print("  优化效果说明:")
    print("=" * 60)
    print("1. 自定义词典: 200+ 法律专业术语强制正确分词")
    print("2. 同义词映射: 100+ 口语表达映射到标准法律术语")
    print("3. 术语变体: 30+ 法律概念变体扩展")
    print("4. 双gram模糊匹配: 文本双字匹配扩展召回")
    print("5. TF-IDF + TextRank 双算法融合")
    print()
    print("  生僻词适配示例:")
    print("    '碰瓷 → 敲诈勒索")
    print("    '炒鱿鱼 → 解除合同")
    print("    '醉驾 → 危险驾驶")
    print("    '过劳死 → 劳动争议")
    print()


if __name__ == "__main__":
    test_nlp_enhancements()
