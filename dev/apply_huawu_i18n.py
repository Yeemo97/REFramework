#!/usr/bin/env python3
"""Generate the Huawu dictionary and patch display-only call sites in a fresh checkout."""
from pathlib import Path
import json
import re

root = Path(__file__).resolve().parents[1]
words = root / "src/huawu_dict"
imgui = root / "dependencies/imgui"
table = {}


def fnv(key):
    h = 0x811c9dc5
    for byte in key.encode("utf-8"):
        h = ((h ^ byte) * 0x01000193) & 0xffffffff
    return h


def generate():
    for path in [*sorted(words.glob("part_*.inc")), words / "extra_01424.inc"]:
        for row in path.read_text(encoding="utf-8").splitlines():
            m = re.fullmatch(r'\s*\{0x([0-9A-Fa-f]{8})u, (".*")\},\s*', row)
            if not m or int(m[1], 16) in table:
                raise ValueError(f"{path}: invalid or duplicate entry {row}")
            table[int(m[1], 16)] = json.loads(m[2])
    if len(table) != 4635:
        raise ValueError("Huawu 01424 base dictionary is incomplete")
    # Old title entry whose original window string is unavailable.
    table[0xA583A52C] = "REFramework 简体中文移植版（Nightly 01481）"
    rows = json.loads((words / "zh_01481.json").read_text(encoding="utf-8"),
                      object_pairs_hook=list)
    specs = re.compile(r"%[-+ #0.*0-9hljztL]*[diouxXfFeEgGaAcsp%]")
    seen = set()
    for key, value in rows:
        code = fnv(key)
        if not value or code in seen or "\0" in value:
            raise ValueError(f"Invalid or colliding UI key: {key}")
        if specs.findall(key) != specs.findall(value) or key.count("%") != value.count("%"):
            raise ValueError(f"Conversion mismatch: {key}")
        table[code] = value
        seen.add(code)
    generated = "".join("    {0x%08Xu, %s},\n" % (n, json.dumps(t, ensure_ascii=False))
                        for n, t in sorted(table.items()))
    (words / "generated.inc").write_text(generated, encoding="utf-8", newline="\n")
    print(f"Huawu: {len(table)} entries, {len(table)-4635} added, {len(rows)+4635-len(table)} revised plus title")


def edit(path, patches):
    text = path.read_text(encoding="utf-8")
    for old, new, expected in patches:
        if text.count(old) != expected:
            raise ValueError(f"Check upstream changes in {path.name}: {old!r}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Patched {path.name}")


generate()
header = '#include "imgui.h"\n#ifndef IMGUI_DISABLE\n#include "imgui_internal.h"\n'
inc = (header, header + '#include "../../src/HuawuI18NCore.hpp"\n', 1)


def translate_before(anchor, first, last):
    return (anchor, f"""    const auto huawu_text = huawu_i18n::translate({first}, {last});
    {first} = huawu_text.data;
    {last} = huawu_text.data + huawu_text.size;
""" + anchor, 1)


edit(imgui / "imgui.cpp", [
    inc,
    translate_before("    ImVec2 text_size = font->CalcTextSizeA(font_size, FLT_MAX, wrap_width, text, text_display_end, NULL);",
                     "text", "text_display_end"),
    translate_before("    const ImVec2 text_size = text_size_if_known ? *text_size_if_known : CalcTextSize(text, text_end_full, false, 0.0f);",
                     "text", "text_end_full"),
])
edit(imgui / "imgui_draw.cpp", [
    inc,
    translate_before("    font->RenderText(this, font_size, pos, col, clip_rect, text_begin, text_end, wrap_width, cpu_fine_clip_rect != NULL);",
                     "text_begin", "text_end"),
])
input_anchor = "    const char* buf_display = buf_display_from_state ? state->TextA.Data : buf; //-V595"
edit(imgui / "imgui_widgets.cpp", [
    inc,
    ("    ImFormatStringToTempBufferV(", "    fmt = huawu_i18n::format(fmt);\n    ImFormatStringToTempBufferV(", 6),
    (input_anchor, input_anchor + "\n    const huawu_i18n::InputScope huawu_input(buf_display);", 1),
])
# Keep report strings, file names, stable tree IDs and the original reason enum unchanged.
detector = root / "src/mods/FaultyFileDetector.cpp"
edit(detector, [
    ('#include "FaultyFileDetector.hpp"', '#include "FaultyFileDetector.hpp"\n#include "../HuawuI18NCore.hpp"', 1),
    ('notif.text = std::format("[{}] {}", faulty_reason_to_string(reason),',
     'notif.text = std::format("[{}] {}", huawu_i18n::translate(faulty_reason_to_string(reason)).data,', 1),
    ('ImGui::TreeNode(std::format("{} ({})", info.label, files.size()).c_str())',
     'ImGui::TreeNode(std::format("{} ({})", info.label, files.size()).c_str(), "%s (%zu)", huawu_i18n::translate(info.label).data, files.size())', 1),
])
