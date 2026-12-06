"""compile을 한 기동의 Gemma가 동시 요청을 받아도 버티는지 보는 일회성 확인. 서빙 파드 안에서 돌린다.

  kubectl -n inference exec -i <Gemma 파드> -c vllm -- python3 - < load-check.py

동시 64건을 두 번 보내고, 그동안 KV 캐시 사용률과 실행 중 요청 수의 최댓값을 지표에서 읽는다.
측정이 아닌 동작 확인이다. 프롬프트는 요청마다 다른 무작위 단어다.
"""
import asyncio
import json
import random
import re
import string
import time

import aiohttp

BASE = "http://localhost:8000"
CONCURRENCY, ROUNDS, WORDS, MAX_TOKENS = 64, 2, 130, 128


def prompt(rng):
    return " ".join("".join(rng.choices(string.ascii_lowercase, k=5)) for _ in range(WORDS))


async def one(session, text):
    body = {"model": "gemma-4-31b", "messages": [{"role": "user", "content": text}], "max_tokens": MAX_TOKENS, "temperature": 0}
    try:
        async with session.post(f"{BASE}/v1/chat/completions", json=body) as response:
            data = await response.json()
            if response.status != 200:
                return {"ok": False, "status": response.status, "error": json.dumps(data)[:200]}
            return {"ok": True, "prompt": data["usage"]["prompt_tokens"], "completion": data["usage"]["completion_tokens"]}
    except Exception as error:  # 연결이 끊기면 엔진이 죽었다는 뜻이므로 그대로 남긴다
        return {"ok": False, "status": None, "error": repr(error)[:200]}


async def watch(session, peak, stop):
    while not stop.is_set():
        try:
            async with session.get(f"{BASE}/metrics") as response:
                text = await response.text()
            for name in ("kv_cache_usage_perc", "num_requests_running", "num_requests_waiting"):
                match = re.search(rf"^vllm:{name}\{{[^}}]*\}} (\S+)", text, re.M)
                if match:
                    peak[name] = max(peak.get(name, 0.0), float(match.group(1)))
        except Exception:
            pass
        await asyncio.sleep(0.5)


async def main():
    rng = random.Random(20261205)
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=600)) as session:
        for index in range(ROUNDS):
            peak, stop = {}, asyncio.Event()
            watcher = asyncio.create_task(watch(session, peak, stop))
            started = time.time()
            results = await asyncio.gather(*(one(session, prompt(rng)) for _ in range(CONCURRENCY)))
            elapsed = time.time() - started
            stop.set()
            await watcher
            ok = [r for r in results if r["ok"]]
            print(json.dumps({
                "round": index + 1, "sent": len(results), "ok": len(ok), "failed": len(results) - len(ok),
                "seconds": round(elapsed, 1),
                "prompt_tokens": sum(r["prompt"] for r in ok), "completion_tokens": sum(r["completion"] for r in ok),
                "peak": {k: round(v, 3) for k, v in peak.items()},
                "errors": [r for r in results if not r["ok"]][:3],
            }, ensure_ascii=False))


asyncio.run(main())
