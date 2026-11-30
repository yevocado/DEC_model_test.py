"""정답 검증: 가능한 답을 전부 대입해 정답이 딱 하나이고 episode의 answer와 같은지 확인.
사용: python3 verify.py case004   (실패하면 exit 1)"""
import json, os, sys
from itertools import permutations, product
HERE = os.path.dirname(os.path.abspath(__file__))

def fb(s, guess):
    """자물쇠 단서용: (자리까지 맞은 개수, 숫자만 맞고 자리 틀린 개수)"""
    strike = sum(a == b for a, b in zip(s, guess))
    common = sum(min(s.count(d), guess.count(d)) for d in set(guess))
    return strike, common - strike

CTX = {"fb": fb, "abs": abs, "sum": sum, "int": int, "len": len, "set": set}

def verify(key):
    e = json.load(open(os.path.join(HERE, 'episodes', key + '.json'), encoding='utf-8'))
    L, typ = e['logic'], e['type']
    print(f"[{key}] {typ} · {e['level']} · 생각할 시간 {e['think']}초")
    if typ == 'story':   # 범인 c를 하나씩 가정 → 거짓 진술 수가 liars와 같은 경우만 해
        sols = []
        for c in L['people']:
            liars = [p for p, cond in L['statements'].items() if not eval(cond, CTX, {'c': c})]
            ok = len(liars) == L['liars'] and (not L.get('culprit_lies') or c in liars) and (not L.get('culprit_truth') or c not in liars)
            print(f"  범인={c}: 거짓말 {liars}", "✓" if ok else "✗")
            if ok: sols.append(c)
    elif typ == 'code':  # 자릿수 전부 대입
        d = L['digits']; n = L.get('length', len(d))
        cands = product(d, repeat=n) if L.get('repeat') else permutations(d, n)
        sols = []
        for p in cands:
            s = ''.join(p); r = [bool(eval(c, CTX, {'s': s})) for c in L['conditions']]
            if all(r): sols.append(s)
            if all(r) or sum(r) >= len(r) - 1:   # 후보가 많으니 정답과 '하나 빼고 다 맞는' 오답만 출력
                print(f"  {s}: " + ' '.join('O' if x else 'X' for x in r), "✓" if all(r) else "")
    elif typ == 'scene': # 주장과 모순되는 단서가 정확히 하나
        print(f"  주장: {L['claim']}")
        sols = []
        for item, state, consistent in L['checks']:
            print(f"  {item}: {state} → {'일치' if consistent else '모순 ✓'}")
            if not consistent: sols.append(item)
    else:
        raise SystemExit(f"unknown type {typ}")
    ok = len(sols) == 1 and str(sols[0]) == str(e['answer'])
    print(f"  해: {sols} / 기대 정답: {e['answer']} →", "통과" if ok else "실패")
    return ok

if __name__ == '__main__':
    sys.exit(0 if all([verify(k) for k in sys.argv[1:]]) else 1)
