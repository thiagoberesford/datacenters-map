#!/usr/bin/env python3
"""Busca os sinais globais diarios (contadores do cabecalho) -> data/daily.json.

Fontes publicas sem chave (TheAIMeters e a referencia): arXiv cs.AI,
registry npm (keywords:llm), GitHub REST (topic:llm), Stack Exchange API.
Fora do MVP, declarado: Adzuna e OpenAI (exigem credenciais) e Hugging Face
(a Hub API deixou de expor X-Total-Count, sem alternativa publica estavel).
Nao faz fetch de assets de Releases do browser; o JSON e servido same-origin.
Falha de uma fonte = sinal com error, nunca um zero fabricado.
"""
import json
import re
import urllib.request
from datetime import datetime, timezone

OUT = "data/daily.json"
UA = {"User-Agent": "datacenters-map/0.1 (personal project; github.com/thiagoberesford/datacenters-map)"}


def get(url, headers=None, timeout=30):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace"), r.headers


def signal(sid, label, source, url, fn):
    try:
        value = fn()
        return {"id": sid, "label": label, "value": value, "source": source, "url": url, "error": False}
    except Exception as e:
        return {"id": sid, "label": label, "value": None, "source": source, "url": url,
                "error": True, "error_detail": str(e)[:200]}


def arxiv_csai():
    body, _ = get("http://export.arxiv.org/api/query?search_query=cat:cs.AI&max_results=1")
    m = re.search(r'totalResults[^>]*>(\d+)', body)
    return int(m.group(1))


def npm_llm():
    body, _ = get("https://registry.npmjs.org/-/v1/search?text=keywords:llm&size=1")
    return json.loads(body)["total"]


def github_llm_repos():
    body, _ = get("https://api.github.com/search/repositories?q=topic:llm&per_page=1")
    return json.loads(body)["total_count"]


def so_llm_posts():
    body, _ = get("https://api.stackexchange.com/2.3/questions?tagged=llm&filter=total&site=stackoverflow")
    return json.loads(body)["total"]


def main():
    signals = [
        signal("arxiv-csai", "arXiv cs.AI papers", "arXiv API",
               "https://arxiv.org/list/cs.AI/all", arxiv_csai),
        signal("npm-llm", "npm llm packages", "npm registry search",
               "https://www.npmjs.com/search?q=keywords%3Allm", npm_llm),
        signal("github-llm", "GitHub llm repos", "GitHub REST API",
               "https://github.com/search?q=topic%3Allm", github_llm_repos),
        signal("so-llm", "Stack Overflow llm posts", "Stack Exchange API",
               "https://stackoverflow.com/questions/tagged/llm", so_llm_posts),
    ]
    out = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "signals": signals,
        "notIncluded": [
            "Adzuna jobs (API key required)",
            "OpenAI models endpoint (API key required)",
            "Hugging Face models (Hub API removed X-Total-Count; no stable public total)",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    ok = [s for s in signals if not s["error"]]
    print(f"daily.json: {len(ok)}/{len(signals)} sinais ok")
    for s in signals:
        print(f"  {s['id']}: {'ok ' + format(s['value'], ',') if not s['error'] else 'ERRO: ' + s['error_detail']}")


if __name__ == "__main__":
    main()
