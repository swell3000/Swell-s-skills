"""Read-only, source-preserving lookup for the local material library (stdlib only)."""

import argparse
import json
import sys
import unicodedata
from pathlib import Path

FIELDS = {
    "防火等级": "fire", "规格": "spec", "安装方式": "install",
    "饰面处理": "finish", "拼缝处理": "seam", "转角收口": "corner",
    "备注": "notes_text", "图中提取文字": "image_area_text",
}
ALIASES = (("grg", "玻璃纤维增强石膏", "玻纤增强石膏",
            "玻璃纤维增强石膏板", "玻纤增强石膏板"),
           ("白色烤漆玻璃", "白玻", "白色背漆玻璃"))


def norm(value):
    return "".join(c for c in unicodedata.normalize("NFKC", str(value)).casefold()
                   if c.isalnum())


def read_records(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    rows = data.get("rows")
    if not isinstance(rows, list):
        raise ValueError("索引缺少 rows 数组，请核对索引结构。")
    for number, row in enumerate(rows, 1):
        if not isinstance(row, list) or len(row) < 14:
            raise ValueError(f"第 {number} 行结构不符合当前索引格式。")
        extra = row[-1] if isinstance(row[-1], dict) else {}
        verified = extra.get("已核对字段") or {}
        if not isinstance(verified, dict):
            raise ValueError(f"第 {number} 行的已核对字段不是对象。")
        yield row, extra, verified


def lookup(path, query, technical=False):
    term = norm(query)
    if not term:
        raise ValueError("查询词不能为空。")
    terms = {term}
    for family in ALIASES:
        if term in {norm(v) for v in family}:
            terms.update(norm(v) for v in family)
    results = []
    for row, extra, verified in read_records(path):
        primary = [row[1], row[2], extra.get("自编编号", ""),
                   extra.get("name", ""), verified.get("产品说明", "")]
        by_name = any((norm(v) == t if t == norm("白玻") else t in norm(v))
                      for t in terms for v in primary)
        # Usage/location and full-page raw text intentionally do not participate.
        by_technical = technical and any(
            t in norm(verified.get(label, extra.get(key, "")))
            for t in terms for label, key in FIELDS.items()
            if key not in ("image_area_text", "notes_text")
        )
        if not (by_name or by_technical):
            continue
        fields = {}
        origins = {}
        for label, key in FIELDS.items():
            if label in verified:
                fields[label] = verified[label]
                origins[label] = "已核对原页"
            else:
                fields[label] = extra.get(key, "")
                origins[label] = "自动提取候选，未核对"
        pdf = Path(row[11])
        results.append({
            "材料名称": row[1], "材料类型": row[0],
            "自编编号": extra.get("自编编号", ""),
            "原项目材料编号": row[2], "项目": row[3],
            "PDF物理页码": row[4], "PDF路径": str(pdf), "源文件可访问": pdf.is_file(),
            "命中方式": "材料名称或编号" if by_name else "技术字段候选",
            "核对方式": verified.get("核对方式", "未核对"),
            "核对日期": verified.get("核对日期", ""),
            "字段": fields, "各字段来源": origins,
            "已核对内容范围": "已核对值可能为摘录，完整要求仍查原页" if verified else "尚未核对原页",
            "自动提取原文候选": {label: extra.get(key, "") for label, key in FIELDS.items()},
        })
    results.sort(key=lambda r: (r["核对方式"] == "未核对", r["项目"], r["PDF物理页码"]))
    return {"查询": query, "来源条数": len(results), "项目数": len({r["项目"] for r in results}),
            "说明": "结果用于定位及摘录，完整技规查原页；同名材料保留各项目各页。结果为空不代表材料不存在。",
            "结果": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="材料名称、原项目编号或自编编号")
    parser.add_argument("--index", type=Path, required=True, help="材料索引 JSON 路径")
    parser.add_argument("--technical", action="store_true", help="额外匹配技术字段候选，仍不使用位置")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(lookup(args.index, args.query, args.technical), ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError) as error:
        parser.exit(2, f"材料检索失败：{error}\n")


if __name__ == "__main__":
    main()
