"""把记忆查询结果接到合成客服草稿上：草稿里写死的事实，必须和记忆的确定答案一致；记忆不确定时，草稿不能断言任何值。
只处理本机合成草稿，不发送。"""
import re

AMOUNT = re.compile(r"(\d+(?:\.\d+)?)\s*(USD|美元)", re.I)
STATUS_WORDS = {
    "delivery_status": {"delivered": ["delivered", "已送达", "已签收"], "in_transit": ["in transit", "运输中", "派送中"]},
    "refund_status": {"approved": ["approved", "已批准"], "pending": ["pending", "待处理", "审核中"], "processed": ["processed", "已处理", "已退款"]},
}


def gate(attr, mem_result, draft):
    asserted = []
    if attr == "refund_amount":
        asserted = [f"{m.group(1)} USD" for m in AMOUNT.finditer(draft)]
    elif attr in STATUS_WORDS:
        low = draft.lower()
        for val, words in STATUS_WORDS[attr].items():
            if any(w in low for w in words):
                asserted.append(val)
    st = mem_result["status"]
    if st == "determined":
        wrong = [a for a in asserted if a != mem_result["value"]]
        if wrong:
            return "需人工核对", f"草稿写了 {wrong}，记忆的确定答案是 {mem_result['value']}"
        return "待人工审核的草稿", "草稿与确定答案一致" if asserted else "草稿没有断言这个事实"
    if asserted:
        return "需人工核对", f"记忆为 {st}（{mem_result['reason']}），草稿却断言了 {asserted}"
    return "待人工审核的草稿", f"记忆为 {st}，草稿没有断言这个事实"
