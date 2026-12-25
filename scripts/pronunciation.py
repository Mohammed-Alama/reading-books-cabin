from __future__ import annotations

from functools import lru_cache
import re
from typing import Any

import cmudict

# ARPAbet -> General American IPA mapping
ARPABET_CONSONANTS: dict[str, str] = {
    "B": "b",
    "CH": "tʃ",
    "D": "d",
    "DH": "ð",
    "F": "f",
    "G": "ɡ",
    "HH": "h",
    "JH": "dʒ",
    "K": "k",
    "L": "l",
    "M": "m",
    "N": "n",
    "NG": "ŋ",
    "P": "p",
    "R": "r",
    "S": "s",
    "SH": "ʃ",
    "T": "t",
    "TH": "θ",
    "V": "v",
    "W": "w",
    "Y": "j",
    "Z": "z",
    "ZH": "ʒ",
}

ARPABET_VOWELS: dict[str, tuple[str, str]] = {
    # (stressed_ipa, unstressed_ipa)
    "AA": ("ɑː", "ɑ"),
    "AE": ("æ", "æ"),
    "AH": ("ʌ", "ə"),
    "AO": ("ɔː", "ɔ"),
    "AW": ("aʊ", "aʊ"),
    "AY": ("aɪ", "aɪ"),
    "EH": ("ɛ", "ɛ"),
    "ER": ("ɜːr", "ər"),
    "EY": ("eɪ", "eɪ"),
    "IH": ("ɪ", "ɪ"),
    "IY": ("iː", "i"),
    "OW": ("oʊ", "oʊ"),
    "OY": ("ɔɪ", "ɔɪ"),
    "UH": ("ʊ", "ʊ"),
    "UW": ("uː", "u"),
}

# ARPAbet -> beginner-friendly syllable respelling chunks
ARPABET_RESP: dict[str, str] = {
    "AA": "ah", "AE": "a", "AH": "uh", "AO": "aw", "AW": "ow", "AY": "eye",
    "EH": "eh", "ER": "er", "EY": "ay", "IH": "i", "IY": "ee", "OW": "oh",
    "OY": "oy", "UH": "oo", "UW": "oo",
    "B": "b", "CH": "ch", "D": "d", "DH": "th", "F": "f", "G": "g",
    "HH": "h", "JH": "j", "K": "k", "L": "l", "M": "m", "N": "n",
    "NG": "ng", "P": "p", "R": "r", "S": "s", "SH": "sh", "T": "t",
    "TH": "th", "V": "v", "W": "w", "Y": "y", "Z": "z", "ZH": "zh",
}

# Curated exact IPA & respelling for software engineering terms often absent from CMU
TECH_IPA_OVERRIDES: dict[str, tuple[str, str]] = {
    "orthogonality": ("/ˌɔːr.θɒɡ.əˈnæl.ə.ti/", "or-tho-go-NAL-i-ty"),
    "orthogonal": ("/ɔːrˈθɒɡ.ə.nəl/", "or-THOG-uh-nul"),
    "reversibility": ("/rɪˌvɜːr.səˈbɪl.ə.ti/", "ri-ver-suh-BIL-i-tee"),
    "reversible": ("/rɪˈvɜːr.sə.bəl/", "ri-VER-suh-bul"),
    "idempotency": ("/ˌaɪ.dɛmˈpoʊ.tən.si/", "eye-dem-POH-tun-see"),
    "idempotent": ("/aɪˈdɛm.pə.tənt/", "eye-DEM-puh-tunt"),
    "decouple": ("/diːˈkʌp.əl/", "dee-KUP-ul"),
    "decoupled": ("/diːˈkʌp.əld/", "dee-KUP-uld"),
    "decoupling": ("/diːˈkʌp.lɪŋ/", "dee-KUP-ling"),
    "encapsulate": ("/ɪnˈkæp.sjʊ.leɪt/", "in-KAP-syoo-layt"),
    "encapsulation": ("/ɪnˌkæp.sjʊˈleɪ.ʃən/", "in-kap-syoo-LAY-shun"),
    "polymorphism": ("/ˌpɒl.iˈmɔːr.fɪ.zəm/", "pol-ee-MOR-fi-zum"),
    "polymorphic": ("/ˌpɒl.iˈmɔːr.fɪk/", "pol-ee-MOR-fik"),
    "asynchronous": ("/eɪˈsɪŋ.krə.nəs/", "ay-SINK-ruh-nus"),
    "synchronous": ("/ˈsɪŋ.krə.nəs/", "SINK-ruh-nus"),
    "deterministic": ("/dɪˌtɜːr.mɪˈnɪs.tɪk/", "di-ter-mi-NIS-tik"),
    "nondeterministic": ("/ˌnɒn.dɪˌtɜːr.mɪˈnɪs.tɪk/", "non-di-ter-mi-NIS-tik"),
    "heuristic": ("/hjʊˈrɪs.tɪk/", "hyoo-RIS-tik"),
    "heuristics": ("/hjʊˈrɪs.tɪks/", "hyoo-RIS-tiks"),
    "declaratively": ("/dɪˈklær.ə.tɪv.li/", "di-KLAIR-uh-tiv-lee"),
    "declarative": ("/dɪˈklær.ə.tɪv/", "di-KLAIR-uh-tiv"),
    "immutability": ("/ɪˌmjuː.təˈbɪl.ə.ti/", "i-myoo-tuh-BIL-i-tee"),
    "immutable": ("/ɪˈmjuː.tə.bəl/", "i-MYOO-tuh-bul"),
    "observability": ("/əbˌzɜːr.vəˈbɪl.ə.ti/", "ub-zer-vuh-BIL-i-tee"),
    "extensibility": ("/ɪkˌstɛn.səˈbɪl.ə.ti/", "ik-sten-suh-BIL-i-tee"),
    "maintainability": ("/meɪnˌteɪ.nəˈbɪl.ə.ti/", "mayn-tay-nuh-BIL-i-tee"),
    "scalability": ("/ˌskeɪ.ləˈbɪl.ə.ti/", "skay-luh-BIL-i-tee"),
    "interoperability": ("/ˌɪn.tərˌɒp.ər.əˈbɪl.ə.ti/", "in-ter-op-er-uh-BIL-i-tee"),
    "serialization": ("/ˌsɪr.i.ə.laɪˈzeɪ.ʃən/", "seer-ee-uh-ly-ZAY-shun"),
    "deserialization": ("/diːˌsɪr.i.ə.laɪˈzeɪ.ʃən/", "dee-seer-ee-uh-ly-ZAY-shun"),
    "memoization": ("/ˌmɛm.oʊ.aɪˈzeɪ.ʃən/", "mem-oh-eye-ZAY-shun"),
    "microservice": ("/ˈmaɪ.kroʊˌsɜːr.vɪs/", "MY-kroh-ser-vis"),
    "microservices": ("/ˈmaɪ.kroʊˌsɜːr.vɪ.sɪz/", "MY-kroh-ser-vi-siz"),
    "refactor": ("/riːˈfæk.tər/", "ree-FAK-ter"),
    "refactoring": ("/riːˈfæk.tər.ɪŋ/", "ree-FAK-ter-ing"),
    "middleware": ("/ˈmɪd.əl.wɛər/", "MID-ul-wair"),
    "monolith": ("/ˈmɒn.ə.lɪθ/", "MON-uh-lith"),
    "monolithic": ("/ˌmɒn.əˈlɪθ.ɪk/", "mon-uh-LITH-ik"),
    "codebase": ("/ˈkoʊd.beɪs/", "KOHD-bayss"),
    "sharding": ("/ˈʃɑːr.dɪŋ/", "SHAR-ding"),
    "backpressure": ("/ˈbækˌprɛʃ.ər/", "BAK-presh-er"),
    "deadlock": ("/ˈdɛd.lɒk/", "DED-lok"),
    "kubernetes": ("/ˌkuː.bərˈnɛt.iːz/", "koo-ber-NET-eez"),
    "cache": ("/kæʃ/", "KASH"),
    "caching": ("/ˈkæʃ.ɪŋ/", "KASH-ing"),
    "queue": ("/kjuː/", "KYOO"),
    "queues": ("/kjuːz/", "KYOOZ"),
    "schema": ("/ˈskiː.mə/", "SKEE-muh"),
    "schemas": ("/ˈskiː.məz/", "SKEE-muhz"),
    "daemon": ("/ˈdiː.mən/", "DEE-mun"),
    "facade": ("/fəˈsɑːd/", "fuh-SAHD"),
    "paradigm": ("/ˈpær.ə.daɪm/", "PAIR-uh-dime"),
    "paradigms": ("/ˈpær.ə.daɪmz/", "PAIR-uh-dimez"),
    "ubiquitous": ("/juːˈbɪk.wɪ.təs/", "yoo-BIK-wi-tus"),
    "ubiquity": ("/juːˈbɪk.wɪ.ti/", "yoo-BIK-wi-tee"),
    "pragmatic": ("/præɡˈmæt.ɪk/", "prag-MAT-ik"),
    "pragmatism": ("/ˈpræɡ.mə.tɪ.zəm/", "PRAG-muh-tiz-um"),
    "entropy": ("/ˈɛn.trə.pi/", "EN-truh-pee"),
    "invariant": ("/ɪnˈvɛər.i.ənt/", "in-VAIR-ee-unt"),
    "invariants": ("/ɪnˈvɛər.i.ənts/", "in-VAIR-ee-unts"),
    "regex": ("/ˈrɛdʒ.ɛks/", "REJ-eks"),
    "tuple": ("/ˈtjuː.pəl/", "TOO-pul"),
    "enum": ("/ˈiː.nʌm/", "EE-num"),
    "webhook": ("/ˈwɛb.hʊk/", "WEB-hook"),
    "linter": ("/ˈlɪn.tər/", "LIN-ter"),
    "devops": ("/ˈdɛv.ɒps/", "DEV-ops"),
    "graphql": ("/ˌɡræf.kjuːˈɛl/", "graf-kyoo-EL"),
    "oauth": ("/ˈoʊ.ɔːθ/", "OH-awth"),
    "api": ("/ˌeɪ.piːˈaɪ/", "ay-pee-EYE"),
    "sdk": ("/ˌɛs.diːˈkeɪ/", "es-dee-KAY"),
    "cli": ("/ˌsiː.ɛlˈaɪ/", "see-el-EYE"),
    "sql": ("/ˌɛs.kjuːˈɛl/", "es-kyoo-EL"),
    "nosql": ("/ˌnoʊˈsiː.kwəl/", "noh-SEE-kwul"),
    "orm": ("/ˌoʊ.ɑːrˈɛm/", "oh-ar-EM"),
    "jwt": ("/ˌdʒeɪ.dʌb.əl.juːˈtiː/", "jay-dub-ul-yoo-TEE"),
}


@lru_cache(maxsize=1)
def _cmu_dict() -> dict[str, list[list[str]]]:
    return cmudict.dict()


def _is_vowel_phone(phone: str) -> bool:
    return bool(phone) and phone[-1] in ("0", "1", "2")


def _phones_to_ipa_and_syllables(phones: list[str]) -> tuple[str, str]:
    """Convert a CMU ARPAbet phone list into syllabified IPA and a plain respelling."""
    # Group phonemes into rough syllables around each vowel nucleus
    vowel_indices = [i for i, p in enumerate(phones) if _is_vowel_phone(p)]
    if not vowel_indices:
        raw_ipa = "".join(ARPABET_CONSONANTS.get(p, p.lower()) for p in phones)
        return raw_ipa, raw_ipa

    syllables: list[list[str]] = []
    start = 0
    for idx, v_pos in enumerate(vowel_indices):
        if idx == len(vowel_indices) - 1:
            syllables.append(phones[start:])
        else:
            next_v = vowel_indices[idx + 1]
            c_count = next_v - v_pos - 1
            split_at = v_pos + 1 + (0 if c_count <= 1 else c_count // 2)
            syllables.append(phones[start:split_at])
            start = split_at

    ipa_parts: list[str] = []
    resp_parts: list[str] = []
    for s_idx, syl in enumerate(syllables):
        stress = ""
        is_primary = False
        syl_ipa: list[str] = []
        syl_resp: list[str] = []
        for phone in syl:
            if _is_vowel_phone(phone):
                base, lvl = phone[:-1], phone[-1]
                if lvl == "1":
                    stress = "ˈ"
                    is_primary = True
                elif lvl == "2":
                    stress = "ˌ"
                s_ipa, u_ipa = ARPABET_VOWELS.get(base, (base.lower(), base.lower()))
                syl_ipa.append(s_ipa if lvl in ("1", "2") else u_ipa)
                syl_resp.append(ARPABET_RESP.get(base, base.lower()))
            else:
                syl_ipa.append(ARPABET_CONSONANTS.get(phone, phone.lower()))
                syl_resp.append(ARPABET_RESP.get(phone, phone.lower()))
        chunk_ipa = "".join(syl_ipa)
        if stress:
            ipa_parts.append(stress + chunk_ipa)
        elif s_idx > 0:
            ipa_parts.append("." + chunk_ipa)
        else:
            ipa_parts.append(chunk_ipa)
        chunk_resp = "".join(syl_resp)
        resp_parts.append(chunk_resp.upper() if is_primary and len(syllables) > 1 else chunk_resp)

    ipa_joined = "".join(ipa_parts).replace(".ˈ", "ˈ").replace(".ˌ", "ˌ")
    return ipa_joined, "-".join(resp_parts)


def _grapheme_fallback_ipa(word: str) -> tuple[str, str]:
    """Deterministic English letter-to-IPA fallback so even coined words always have IPA."""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return "", ""
    rules = [
        ("tion", "ʃən"), ("sion", "ʒən"), ("cious", "ʃəs"), ("tious", "ʃəs"),
        ("ough", "oʊ"), ("igh", "aɪ"), ("tch", "tʃ"), ("dge", "dʒ"),
        ("ch", "tʃ"), ("sh", "ʃ"), ("th", "θ"), ("ph", "f"), ("wh", "w"),
        ("qu", "kw"), ("ck", "k"), ("ng", "ŋ"), ("ee", "iː"), ("ea", "iː"),
        ("oo", "uː"), ("ou", "aʊ"), ("ow", "oʊ"), ("ai", "eɪ"), ("ay", "eɪ"),
        ("oi", "ɔɪ"), ("oy", "ɔɪ"), ("au", "ɔː"), ("aw", "ɔː"), ("er", "ər"),
        ("ar", "ɑːr"), ("or", "ɔːr"), ("ir", "ɜːr"), ("ur", "ɜːr"),
        ("c", "k"), ("x", "ks"), ("y", "i"), ("j", "dʒ"),
    ]
    out: list[str] = []
    i = 0
    while i < len(w):
        matched = False
        for pat, rep in rules:
            if w.startswith(pat, i):
                out.append(rep)
                i += len(pat)
                matched = True
                break
        if not matched:
            ch = w[i]
            if ch == "e" and i == len(w) - 1 and len(w) > 2:
                i += 1
                continue
            out.append({"a": "æ", "e": "ɛ", "i": "ɪ", "o": "ɒ", "u": "ʌ"}.get(ch, ch))
            i += 1
    ipa = "".join(out)
    # Simple syllable split for respelling
    syls = re.findall(r"[^aeiouy]*[aeiouy]+(?:[^aeiouy](?=[^aeiouy]))?", w) or [w]
    return ipa, "-".join(syls)


def _lookup_single_word(raw: str) -> tuple[str, str]:
    cleaned = re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9]+$", "", raw or "")
    if not cleaned:
        return "", ""
    low = cleaned.lower()

    # 1. Curated software & tricky overrides
    if low in TECH_IPA_OVERRIDES:
        ipa, syl = TECH_IPA_OVERRIDES[low]
        return ipa.strip("/"), syl

    # 2. Direct CMU dictionary lookup (134k+ words)
    cmu = _cmu_dict()
    if low in cmu and cmu[low]:
        return _phones_to_ipa_and_syllables(cmu[low][0])

    # 3. Morphological suffix/prefix decomposition against CMU
    suffix_rules = [
        ("ability", "able", "əˈbɪl.ə.ti", "-uh-BIL-i-tee"),
        ("ibility", "ible", "əˈbɪl.ə.ti", "-uh-BIL-i-tee"),
        ("ically", "ic", "ɪ.kli", "-ik-lee"),
        ("ingly", "ing", "li", "-lee"),
        ("ness", "", "nəs", "-nus"),
        ("ment", "", "mənt", "-munt"),
        ("less", "", "ləs", "-lus"),
        ("able", "", "ə.bəl", "-uh-bul"),
        ("ible", "", "ə.bəl", "-uh-bul"),
        ("ly", "", "li", "-lee"),
        ("ing", "", "ɪŋ", "-ing"),
        ("ed", "", "d", "-d"),
        ("es", "", "ɪz", "-iz"),
        ("s", "", "z", "-z"),
    ]
    for suf, stem_add, ipa_suf, resp_suf in suffix_rules:
        if low.endswith(suf) and len(low) > len(suf) + 2:
            stem = low[: -len(suf)] + stem_add
            for cand in (stem, stem + "e"):
                if cand in TECH_IPA_OVERRIDES:
                    b_ipa, b_resp = TECH_IPA_OVERRIDES[cand]
                    return f"{b_ipa.strip('/')}.{ipa_suf}", f"{b_resp}{resp_suf}"
                if cand in cmu and cmu[cand]:
                    b_ipa, b_resp = _phones_to_ipa_and_syllables(cmu[cand][0])
                    return f"{b_ipa}.{ipa_suf}", f"{b_resp}{resp_suf}"

    prefix_rules = [
        ("non", "ˌnɒn", "non-"),
        ("un", "ˌʌn", "un-"),
        ("re", "ˌriː", "ree-"),
        ("pre", "ˌpriː", "pree-"),
        ("de", "ˌdiː", "dee-"),
        ("micro", "ˈmaɪ.kroʊ", "my-kroh-"),
        ("multi", "ˌmʌl.ti", "mul-tee-"),
        ("auto", "ˌɔː.toʊ", "aw-toh-"),
        ("sub", "ˌsʌb", "sub-"),
        ("over", "ˌoʊ.vər", "oh-ver-"),
        ("under", "ˌʌn.dər", "un-der-"),
    ]
    for pre, ipa_pre, resp_pre in prefix_rules:
        if low.startswith(pre) and len(low) > len(pre) + 2:
            rest = low[len(pre) :]
            if rest in TECH_IPA_OVERRIDES:
                b_ipa, b_resp = TECH_IPA_OVERRIDES[rest]
                return f"{ipa_pre}.{b_ipa.strip('/')}", f"{resp_pre}{b_resp}"
            if rest in cmu and cmu[rest]:
                b_ipa, b_resp = _phones_to_ipa_and_syllables(cmu[rest][0])
                return f"{ipa_pre}.{b_ipa}", f"{resp_pre}{b_resp}"

    # 4. Deterministic grapheme fallback
    return _grapheme_fallback_ipa(low)


@lru_cache(maxsize=4096)
def get_pronunciation(text: str) -> dict[str, str]:
    """Always return non-empty IPA (/.../) and syllable guide for any English word, compound, or phrase."""
    cleaned = re.sub(r"\s+", " ", (text or "")).strip(" \t\r\n.,;:!?\"'()[]{}")
    if not cleaned:
        return {"ipa": "", "syllables": ""}

    low = cleaned.lower()
    if low in TECH_IPA_OVERRIDES:
        ipa, syl = TECH_IPA_OVERRIDES[low]
        return {"ipa": ipa, "syllables": syl}

    # Split multi-word phrases & hyphenated compounds (e.g., "transaction-oriented", "tracer bullet")
    tokens = [t for t in re.split(r"[\s\-/]+", cleaned) if re.search(r"[A-Za-z]", t)]
    if not tokens:
        return {"ipa": "", "syllables": ""}

    ipa_tokens: list[str] = []
    syl_tokens: list[str] = []
    for tok in tokens:
        t_ipa, t_syl = _lookup_single_word(tok)
        if t_ipa:
            ipa_tokens.append(t_ipa)
        if t_syl:
            syl_tokens.append(t_syl)

    full_ipa = f"/{' '.join(ipa_tokens)}/" if ipa_tokens else ""
    full_syl = " · ".join(syl_tokens) if len(syl_tokens) > 1 else (syl_tokens[0] if syl_tokens else "")
    return {"ipa": full_ipa, "syllables": full_syl}
