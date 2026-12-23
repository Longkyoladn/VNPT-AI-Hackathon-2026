"""Mô phỏng bộ giữ nhịp bằng đồng hồ ảo: python tools/pace_sim.py [tệp llm.py khác để so]   (không mạng, không token)

Gateway giả đếm request theo phút đồng hồ, có thêm người dùng khác chung key. Mỗi luồng làm lần lượt các bước: chờ nhịp -> model -> công cụ.
In ra: số bước mỗi luồng làm được trong 540 giây, số lần 429, request mỗi phút.
"""
import asyncio, importlib.util, pathlib, random, selectors, statistics as st, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))


class Jump(selectors.SelectSelector):
    """Không có việc thì nhảy thẳng tới mốc kế tiếp thay vì ngồi chờ."""
    now = 0.0

    def select(self, timeout=None):
        self.now += timeout or 0
        return super().select(0)


class Loop(asyncio.SelectorEventLoop):
    def __init__(self):
        self.jump = Jump()
        super().__init__(self.jump)

    def time(self):
        return self.jump.now


def load(path):
    spec = importlib.util.spec_from_file_location("pace_" + pathlib.Path(path).stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(mod, n, limit, others, seed, tasks=6, procs=1, kind=(3.5, 4.0), **kw):
    rnd, loop = random.Random(seed), Loop()
    random.seed(seed)
    asyncio.set_event_loop(loop)
    start = rnd.uniform(0, 60)
    clock, wall = loop.time, lambda: start + loop.time()
    lims = [mod.Limiter(8, clock=clock, wall=wall, **kw) for _ in range(procs)]
    count, foreign, steps, bad, sent = {}, {}, [], 0, 0

    async def stream(i):
        nonlocal bad, sent
        lim = lims[i % procs]
        for t in range(tasks):
            t0, k = clock(), 0
            while clock() - t0 < 540:
                try:
                    await lim.acquire(f"{i}.{t}", t0 + 565)
                except mod.OutOfTime:
                    break
                sent += 1
                m = int(wall() // 60)
                count[m] = count.get(m, 0) + 1
                if count[m] + foreign.setdefault(m, rnd.randint(*others)) > limit:
                    bad += 1
                    await asyncio.sleep(0.05)
                    lim.rejected(None)
                    continue
                await asyncio.sleep(rnd.lognormvariate(0, 0.5) * kind[0])
                lim.ok()
                k += 1
                await asyncio.sleep(rnd.uniform(0.7, 1.3) * kind[1])
            steps.append(k)
            await asyncio.sleep(25)

    async def all_():
        await asyncio.gather(*[stream(i) for i in range(n)])
    loop.run_until_complete(all_())
    mins = clock() / 60
    loop.close()
    return st.mean(steps), bad, sent / mins


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    here = pathlib.Path(__file__).parent.parent / "bengbeng/llm.py"
    mods = [("mới", load(here), {"ceiling": 14})] + [("so", load(p), {}) for p in sys.argv[1:]]
    print("gateway, luồng, tiến trình | " + " | ".join(f"{n}: bước/lượt, số 429, request/phút" for n, _, _ in mods))
    for limit, others in ((9, (0, 0)), (9, (0, 5)), (12, (0, 3)), (12, (0, 0)), (20, (0, 0)), (60, (0, 0))):
        for n, procs in ((1, 1), (2, 1), (3, 1), (4, 1), (4, 2)):
            cells = []
            for _, m, kw in mods:
                r = [run(m, n, limit, others, s, procs=procs, **kw) for s in range(6)]
                cells.append("{:5.1f} {:5.1f} {:5.1f}".format(*[st.mean(x) for x in zip(*r)]))
            print(f"{limit:3d}/phút, người khác {others[0]}-{others[1]}, n={n}, p={procs} | " + " | ".join(cells))
