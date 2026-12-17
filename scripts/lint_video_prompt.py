#!/usr/bin/env python3
"""
Mechanical & Logic Preflight Linter for AI Video Prompts (HappyWan / MiniMax-H3).
Checks banned cross-tier tokens, negative-token poisoning, image reference index mismatches,
rigid timestamp overloading, hollow combat clichés, and missing character hard anchors.

Usage:
    python lint_video_prompt.py prompt.txt --tier 2d --refs 3 --duration 3 --anchors "白紫双龙翼,双弯白龙角"
"""
import argparse
import re
import sys
from pathlib import Path

TIER_BANNED = {
    "2d": ["Live2D", "live2d", "赛璐璐", "3D", "3d", "PBR", "UE5", "塑料", "牵手", "缓慢", "柔弱", "惊慌"],
    "cel3d": ["FF7RE", "FINAL FANTASY VII", "皮下散射", "毛孔", "2D平面立绘", "splash art", "flat 2D anime"],
    "cg3d": ["2D手绘", "漫画草稿", "flat 2D", "赛璐璐"],
    "live": ["FACS", "AU1", "AU2", "AU4", "AU6", "AU7", "AU12", "AU15", "AU17", "赛璐璐", "Live2D"],
}

NEGATIVE_PATTERNS = [
    r"(?:严禁|禁止|不要|绝不|切勿|告别|杜绝|避免)[^\s，。；！？、]{1,12}",
    r"(?:无|不切|不见|没有)(?:镂空|立柱|花瓶柱|特写|切镜|城堡|连击|法令纹|油光)[^\s，。；！？、]{0,6}",
]

HOLLOW_CLICHES = [
    "激烈对打", "激烈互殴", "激烈交锋", "拳脚相撞", "兵器碰撞",
    "史诗级", "电影级大片", "很有张力", "无缝衔接", "保持一致",
]


def lint_prompt(text: str, tier: str, ref_count: int | None, duration: float | None, anchors: list[str], single_hit: bool):
    errors = []
    warnings = []

    # 1. Tier banned tokens
    for bad in TIER_BANNED.get(tier, []):
        if bad in text:
            errors.append(f"[BANNED_TOKEN] 命中 {tier} 档位违禁词: '{bad}'（会触发错误画风/伪影，请删除或改写为纯正向描述）")

    # 2. Negative-token poisoning check
    neg_hits = []
    for pat in NEGATIVE_PATTERNS:
        for m in re.finditer(pat, text):
            phrase = m.group(0)
            # Allow standard minimal audio silence tag if short
            if any(ok in phrase for ok in ["无人声", "无对白", "无字幕", "无文字", "无配乐"]):
                continue
            neg_hits.append(phrase)
    if neg_hits:
        warnings.append(
            "[NEGATIVE_POISONING] 检测到可能反向激活错误元素的否定短语，建议改为纯正向描写画面里“有什么”:\n  - "
            + "\n  - ".join(dict.fromkeys(neg_hits))
        )

    # 3. Reference image index alignment check (图N / <Picture N>)
    cn_refs = sorted({int(x) for x in re.findall(r"图(\d+)", text)})
    en_refs = sorted({int(x) for x in re.findall(r"<Picture\s+(\d+)>", text, flags=re.IGNORECASE)})
    all_refs = sorted(set(cn_refs) | set(en_refs))
    if ref_count is not None and all_refs:
        if max(all_refs) > ref_count:
            errors.append(f"[REF_INDEX_OVERFLOW] 正文引用了图号 {all_refs}，但实际只传入 {ref_count} 张参考图！")
        missing_idx = [i for i in range(1, ref_count + 1) if i not in all_refs]
        if missing_idx:
            warnings.append(f"[REF_UNUSED] 传入了 {ref_count} 张参考图，但正文未引用编号: {missing_idx}（确认是否多余传图导致模型塞入无关实体）")

    # 4. Rigid timestamp check & duration-density sanity
    ts_hits = re.findall(r"\b\d+(?:\.\d+)?\s*[-–~]\s*\d+(?:\.\d+)?\s*[sS秒]", text)
    if len(ts_hits) >= 3 and tier == "2d":
        warnings.append(f"[RIGID_TIMESTAMPS] 检测到 {len(ts_hits)} 处硬性秒数切分 {ts_hits[:5]}；HappyWan 叙事长段建议改为自然呼吸节拍词防动作变形")

    if single_hit and duration is not None and duration > 3.0:
        warnings.append(f"[DURATION_OVERLOAD] 标记为单次孤立动作，但时长设为 {duration}s（>3s 易诱发模型自动填塞多余连击，建议压至 2s）")

    # 5. Missing hard character/prop anchors
    for anc in anchors:
        anc = anc.strip()
        if anc and anc not in text:
            errors.append(f"[MISSING_ANCHOR] 缺失核心一致性特征锚: '{anc}'（特写/切镜易丢失该特征）")

    # 6. Hollow clichés check
    cliche_hits = [c for c in HOLLOW_CLICHES if c in text]
    if cliche_hits:
        warnings.append(f"[HOLLOW_CLICHE] 检测到空洞概括词 {cliche_hits}，建议替换为具体接触部位、机位景别与受力结果")

    # 7. Spatial cue sanity reminder
    has_left = any(k in text for k in ["左侧", "画左", "左方", "screen-left", "on the left"])
    has_right = any(k in text for k in ["右侧", "画右", "右方", "screen-right", "on the right"])
    if not (has_left or has_right):
        warnings.append("[SPATIAL_WEAK] 正文未显式锁定画左/画右空间站位，双人交互或切镜易发生左右跳轴")

    # 8. Camera contradiction check (single-take vs cut, fixed vs orbit)
    if any(k in text for k in ["一镜到底", "单一连续镜头", "unbroken", "single take"]):
        if any(k in text for k in ["切至", "切镜头", "猛切", "急切", "cut to"]):
            errors.append("[CAMERA_CONFLICT] 同时写了“一镜到底/单一连续镜头”和“切镜/切至”，镜头指令自相矛盾！")
    if any(k in text for k in ["固定机位", "locked camera", "static camera"]):
        if any(k in text for k in ["环绕", "跟拍", "甩镜", "急拉远", "orbit", "whip-pan"]):
            warnings.append("[CAMERA_OVERLOAD] 同时出现“固定机位”与大幅运镜词，请确认是否分属于不同镜头并写清切换节点")

    # 9. Semantic opposition check (fast sakuga vs anti-motion-blur)
    if any(k in text for k in ["高速", "极速", "fast", "sakuga"]) and any(k in text for k in ["无运动模糊", "no motion blur", "禁止模糊"]):
        warnings.append("[SEMANTIC_OPPOSITION] 高速动作与“无运动模糊”存在语义冲突，会导致物理卡顿抖动")

    return errors, warnings


def main():
    ap = argparse.ArgumentParser(description="Preflight mechanical linter for AI video prompts.")
    ap.add_argument("prompt_file", help="Path to prompt text/markdown file")
    ap.add_argument("--tier", choices=["2d", "cel3d", "cg3d", "live"], default="2d", help="Visual tier")
    ap.add_argument("--refs", type=int, default=None, help="Number of reference images passed to the model")
    ap.add_argument("--duration", type=float, default=None, help="Requested clip duration in seconds")
    ap.add_argument("--anchors", default="", help="Comma-separated mandatory identity/feature anchors")
    ap.add_argument("--single-hit", action="store_true", help="Flag if clip is a single isolated action/strike")
    args = ap.parse_args()

    text = Path(args.prompt_file).read_text(encoding="utf-8")
    anchors = [a for a in args.anchors.split(",") if a.strip()] if args.anchors else []
    errors, warnings = lint_prompt(text, args.tier, args.refs, args.duration, anchors, args.single_hit)

    print(f"=== Prompt Lint Report ({args.prompt_file} | tier={args.tier} | chars={len(text)}) ===")
    if not errors and not warnings:
        print("PASS: 0 errors, 0 warnings.")
        sys.exit(0)

    for e in errors:
        print("ERROR  :", e)
    for w in warnings:
        print("WARNING:", w)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
