#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
script_text.py — 语音稿文本归一化与哈希的唯一实现。

为什么单独抽出来
----------------
make_audio.py 生成音频时，对稿件做 clean_text() 归一化后取 sha256，
写进音频元数据；build_site.py 判断音频是否陈旧时，早期直接对原文取哈希。
两者口径不一致，导致「稿件其实没变、音频其实是新的」却被判成陈旧：

    2026-12-02 原文 sha256 : fcef3455054e0754
               归一化 sha256 : 9c0c72339687fac7  ← 元数据里存的是这个
    页面因此长期显示「语音播报尚未重新合成」。

只要稿件里存在归一化会被消除的字符（首尾空白、连续空行、CRLF、BOM），
这个假警报就会一直挂着。修复方式不是各改各的，而是让两边共用本模块，
从此不可能再对不上。
"""

from __future__ import annotations

import hashlib


def clean_text(raw: str) -> str:
    """清理 TTS 文本：去 BOM、统一换行、压缩多余空白。"""
    text = raw.replace("\ufeff", "")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.strip() for ln in text.split("\n")]
    out: list[str] = []
    blank = False
    for ln in lines:
        if not ln:
            if not blank:
                out.append("")
            blank = True
        else:
            out.append(ln)
            blank = False
    return "\n".join(out).strip()


def sha256_text(text: str) -> str:
    """对已归一化的文本取 sha256。"""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def script_fingerprint(raw: str) -> str:
    """
    稿件的稳定指纹：先归一化再哈希。

    这是「音频是否对应当前稿件」的唯一判定依据，
    make_audio.py（写入）和 build_site.py（校验）必须都调用它。
    """
    return sha256_text(clean_text(raw))
