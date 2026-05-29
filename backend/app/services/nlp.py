import os
import jieba
import jieba.analyse
import re


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DICT_PATH = os.path.join(DATA_DIR, "legal_dict.txt")


LEGAL_STOP_WORDS = set([
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都",
    "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会",
    "着", "没有", "看", "好", "自己", "这", "他", "她", "它", "们",
    "那", "些", "什么", "怎么", "如何", "可以", "能", "应该", "吗",
    "呢", "吧", "啊", "哦", "嗯", "被", "把", "让", "给", "从",
    "向", "对", "与", "及", "等", "之", "其", "或", "但", "而",
    "且", "所", "以", "因", "为", "如果", "虽然", "不过", "因此",
    "于是", "然后", "还有", "关于", "对于", "通过", "进行", "作出",
    "是否", "能够", "是否", "需要", "必须", "应当", "可以", "不得",
    "禁止", "允许", "同意", "认为", "觉得", "可能", "大概", "大约",
])


LEGAL_SYNONYMS = {
    "偷": "盗窃", "偷窃": "盗窃", "偷盗": "盗窃",
    "骗": "诈骗", "骗取": "诈骗", "欺诈": "诈骗",
    "坑": "诈骗", "坑骗": "诈骗", "诓骗": "诈骗",
    "打人": "故意伤害", "殴打": "故意伤害", "打了": "故意伤害",
    "杀伤": "故意伤害", "打伤": "故意伤害", "打成轻伤": "故意伤害",
    "打成重伤": "故意伤害",
    "杀": "故意杀人", "杀了": "故意杀人", "杀死": "故意杀人",
    "谋害": "故意杀人", "毒杀": "故意杀人",
    "欠钱": "违约", "欠债": "违约", "赖账": "违约",
    "欠薪": "劳动争议", "拖欠工资": "劳动争议", "克扣工资": "劳动争议",
    "辞退": "解除合同", "开除": "解除合同", "解雇": "解除合同",
    "解聘": "解除合同", "炒鱿鱼": "解除合同",
    "工伤": "人身损害", "工伤事故": "人身损害", "工伤赔偿": "人身损害",
    "车祸": "交通事故", "撞人": "交通事故", "肇事": "交通事故",
    "闯红灯": "交通肇事", "追尾": "交通事故",
    "借条": "借贷合同", "欠条": "借贷合同", "借款": "借贷合同",
    "货款": "合同纠纷", "工程款": "建设工程合同",
    "房租": "租赁合同", "租金": "租赁合同", "押金": "租赁合同",
    "定金": "定金罚则", "订金": "预付款",
    "违约金": "违约责任", "滞纳金": "违约责任",
    "利息": "借贷利息", "高利": "高利贷",
    "打架": "寻衅滋事", "斗殴": "聚众斗殴", "群殴": "聚众斗殴",
    "骂人": "侮辱", "辱骂": "侮辱", "诽谤": "诽谤",
    "造谣": "诽谤", "诬告": "诬告陷害",
    "拘禁": "非法拘禁", "关押": "非法拘禁", "限制人身自由": "非法拘禁",
    "搜查": "非法搜查", "入室": "非法侵入住宅",
    "闯入": "非法侵入住宅", "私闯民宅": "非法侵入住宅",
    "抢": "抢劫", "抢夺": "抢夺", "打劫": "抢劫",
    "敲诈": "敲诈勒索", "勒索": "敲诈勒索", "要挟": "敲诈勒索",
    "碰瓷": "敲诈勒索",
    "酒驾": "危险驾驶", "醉驾": "危险驾驶", "酒后驾驶": "危险驾驶",
    "超速": "交通违章", "闯红灯": "交通违章",
    "超载": "交通违章", "疲劳驾驶": "交通肇事",
    "过劳死": "劳动争议", "职业病": "工伤认定",
    "社保": "社会保险", "五险一金": "社会保险",
    "公积金": "住房公积金", "医保": "医疗保险",
    "养老": "养老保险", "失业": "失业保险",
    "生育": "生育保险", "工伤险": "工伤保险",
    "产检": "女职工劳动保护", "产假": "女职工劳动保护",
    "哺乳假": "女职工劳动保护", "三期": "女职工劳动保护",
    "竞业禁止": "竞业限制", "保密协议": "商业秘密",
    "知识产权": "著作权", "版权": "著作权",
    "专利": "专利权", "商标": "商标权",
    "侵权": "侵权责任", "抄袭": "著作权侵权",
    "盗版": "著作权侵权", "假冒": "商标侵权",
    "伪劣产品": "产品责任", "假货": "消费者权益保护",
    "欺诈消费者": "消费者权益保护", "虚假宣传": "不正当竞争",
    "垄断": "反垄断", "倾销": "反倾销",
    "环保": "环境保护", "污染": "环境污染责任",
    "噪音": "环境污染责任", "辐射": "高度危险责任",
    "高空坠物": "建筑物和物件损害责任", "物件脱落": "建筑物和物件损害责任",
    "动物咬人": "饲养动物损害责任", "宠物伤人": "饲养动物损害责任",
    "医疗事故": "医疗损害责任", "误诊": "医疗损害责任",
    "漏诊": "医疗损害责任", "医疗过错": "医疗损害责任",
    "食品安全事故": "食品安全责任", "食物中毒": "食品安全责任",
    "故意伤害致人死亡": "故意伤害罪", "故意伤害致人重伤": "故意伤害罪",
    "盗窃未遂": "盗窃罪", "盗窃既遂": "盗窃罪",
    "诈骗未遂": "诈骗罪", "诈骗既遂": "诈骗罪",
    "故意杀人未遂": "故意杀人罪", "故意杀人既遂": "故意杀人罪",
    "共同盗窃": "盗窃罪", "共同诈骗": "诈骗罪",
    "团伙犯罪": "共同犯罪", "集团犯罪": "共同犯罪",
    "主谋": "主犯", "帮凶": "从犯",
    "被胁迫": "胁从犯", "指使": "教唆犯",
    "预备犯罪": "犯罪预备", "着手实施": "犯罪未遂",
    "自动放弃": "犯罪中止", "未得逞": "犯罪未遂",
    "如实供述": "坦白", "主动投案": "自首",
    "揭发他人": "立功", "重大立功": "立功",
    "认罪态度好": "酌定从轻", "积极赔偿": "酌定从轻",
    "取得谅解": "刑事谅解", "谅解书": "刑事谅解",
    "刑事和解": "刑事和解", "附带民事诉讼": "刑事附带民事",
    "退赃退赔": "酌定从轻", "追缴违法所得": "没收违法所得",
    "酌定从轻": "量刑情节", "法定从轻": "量刑情节",
    "从轻处罚": "量刑情节", "减轻处罚": "量刑情节",
    "从重处罚": "量刑情节", "免除处罚": "量刑情节",
    "初犯": "酌定从轻", "偶犯": "酌定从轻",
    "前科": "酌定从重", "累犯": "法定从重",
    "缓刑犯": "社区矫正", "假释犯": "社区矫正",
    "暂予监外执行": "监外执行", "保外就医": "监外执行",
    "管制期间": "社区矫正", "拘役期间": "就近执行",
    "死缓": "死刑缓期执行", "死缓限制减刑": "死刑缓期执行",
    "立即执行": "死刑立即执行", "最高法核准": "死刑复核",
}


TERM_VARIANTS = {
    "故意伤害": ["故意伤害罪", "故意伤害他人", "故意伤害致人", "故意伤害行为"],
    "故意杀人": ["故意杀人罪", "故意杀人行为", "故意杀人既遂", "故意杀人未遂"],
    "盗窃": ["盗窃罪", "盗窃行为", "盗窃财物", "多次盗窃", "入户盗窃"],
    "诈骗": ["诈骗罪", "诈骗行为", "诈骗财物", "合同诈骗", "电信诈骗"],
    "侵占": ["侵占罪", "侵占行为", "侵占财物", "拒不退还", "拒不交出"],
    "抢劫": ["抢劫罪", "抢劫行为", "入户抢劫", "持枪抢劫"],
    "抢夺": ["抢夺罪", "抢夺行为", "抢夺财物"],
    "交通肇事": ["交通肇事罪", "交通肇事行为", "肇事逃逸"],
    "危险驾驶": ["危险驾驶罪", "醉驾", "酒驾", "追逐竞驶"],
    "劳动争议": ["劳动纠纷", "劳动仲裁", "劳动诉讼"],
    "劳动合同": ["劳动合同关系", "解除劳动合同", "终止劳动合同"],
    "经济补偿": ["经济补偿金", "N+1", "2N"],
    "人身损害": ["人身损害赔偿", "身体伤害", "健康权", "生命权"],
    "精神损害": ["精神损害赔偿", "精神抚慰金", "精神损失费"],
    "合同违约": ["违约责任", "违约行为", "合同履行"],
    "借贷合同": ["民间借贷", "借款合同", "借贷纠纷"],
    "房屋租赁": ["租赁合同", "房屋出租", "房租纠纷"],
    "知识产权": ["著作权", "专利权", "商标权", "知识产权侵权"],
    "消费者权益": ["消费者权益保护", "消费者保护", "消费维权"],
    "医疗损害": ["医疗事故", "医疗纠纷", "医疗侵权"],
    "交通事故": ["道路交通事故", "车祸", "交通肇事"],
    "工伤": ["工伤事故", "工伤认定", "工伤保险"],
    "不正当竞争": ["反不正当竞争", "不正当竞争行为"],
    "商业秘密": ["商业秘密保护", "侵犯商业秘密"],
    "环境污染": ["环境污染责任", "环境侵权", "环保责任"],
    "产品责任": ["产品质量责任", "产品侵权", "质量问题"],
    "建筑工程": ["建设工程合同", "工程款", "工程质量"],
}


_pinyin_map = None


def _get_pinyin_map():
    global _pinyin_map
    if _pinyin_map is None:
        _pinyin_map = {}
        for term in LEGAL_SYNONYMS.values():
            key = term[:2] if len(term) >= 2 else term
            if key not in _pinyin_map:
                _pinyin_map[key] = set()
            _pinyin_map[key].add(term)
        for variants in TERM_VARIANTS.values():
            for v in variants:
                key = v[:2] if len(v) >= 2 else v
                if key not in _pinyin_map:
                    _pinyin_map[key] = set()
                _pinyin_map[key].add(v)
    return _pinyin_map


def _load_custom_dict():
    if os.path.exists(DICT_PATH):
        try:
            jieba.load_userdict(DICT_PATH)
            jieba.analyse.set_idf_path(DICT_PATH)
        except Exception:
            pass


_load_custom_dict()


def _expand_with_variants(keywords: list) -> list:
    expanded = []
    for kw in keywords:
        expanded.append(kw)
        for key, variants in TERM_VARIANTS.items():
            if kw in variants or kw == key:
                expanded.extend(variants)
                break
    return list(dict.fromkeys(expanded))


def _synonym_normalize(keywords: list) -> list:
    normalized = []
    for kw in keywords:
        if kw in LEGAL_SYNONYMS:
            normalized.append(LEGAL_SYNONYMS[kw])
        normalized.append(kw)
    return list(dict.fromkeys(normalized))


def _fuzzy_match_text(text: str) -> list:
    matches = []
    pinyin_map = _get_pinyin_map()
    text_chars = text
    for i in range(len(text_chars) - 1):
        bigram = text_chars[i:i + 2]
        if bigram in pinyin_map:
            matches.extend(pinyin_map[bigram])
    return list(dict.fromkeys(matches))


def _extract_ngram_keywords(text: str, n: int = 3) -> list:
    words = [w for w in jieba.cut(text) if w.strip() and w not in LEGAL_STOP_WORDS and len(w) > 1]
    ngrams = []
    for i in range(len(words) - n + 1):
        ngram = "".join(words[i:i + n])
        ngrams.append(ngram)
    return ngrams


def extract_keywords(text: str, top_k: int = 12) -> list:
    if not text or not text.strip():
        return []

    cleaned = re.sub(r"[^\w\u4e00-\u9fa5]", " ", text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    tfidf_keywords = jieba.analyse.extract_tags(cleaned, topK=top_k, withWeight=False)
    textrank_keywords = jieba.analyse.textrank(cleaned, topK=top_k, withWeight=False)

    merged = list(dict.fromkeys(tfidf_keywords + textrank_keywords))

    filtered = [kw for kw in merged if kw not in LEGAL_STOP_WORDS and len(kw) > 1]

    normalized = _synonym_normalize(filtered)

    ngram_keywords = _extract_ngram_keywords(cleaned, 2)
    ngram_filtered = [kw for kw in ngram_keywords if kw not in LEGAL_STOP_WORDS and len(kw) > 1]
    normalized.extend(ngram_filtered)

    fuzzy_matches = _fuzzy_match_text(cleaned)
    normalized.extend(fuzzy_matches)

    expanded = _expand_with_variants(list(dict.fromkeys(normalized)))

    result = [kw for kw in expanded if kw not in LEGAL_STOP_WORDS and len(kw) > 1]
    return list(dict.fromkeys(result))[:top_k]


def segment_text(text: str) -> list:
    if not text:
        return []
    words = jieba.cut(text)
    return [w for w in words if w.strip() and w not in LEGAL_STOP_WORDS]
