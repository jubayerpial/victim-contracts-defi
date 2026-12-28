"""Post-hoc triage of ItyFuzz confirmations (Step 18c). Rules are mechanical and blind to the label.
ART-INFRA  the flagged call/profit happens on canonical infrastructure (Uniswap V3/V4 routers & pool managers,
           PancakeSwap router, position managers, wrapped-native / stablecoin token calls), not on the fuzzed contract
ART-SWEEP  periphery 'sweep' by design: the fuzzer sends wrapped-native to the contract and gets it back via
           unwrap/refund functions (no third-party funds involved)
ART-MAG    imbalance too small to matter (< 0.1% reserve change) or a claimed amount above the coin's total supply
PLAUSIBLE  everything else: the fuzzed contract's own functions move value or shift a pool by >= 0.1%"""
import json, re, csv, sys
# usage: python triage_18c.py <step18 test_results.jsonl> [output.csv]
RESULTS = sys.argv[1] if len(sys.argv) > 1 else 'test_results.jsonl'
OUTCSV = sys.argv[2] if len(sys.argv) > 2 else 'step18c_triage.csv'
INFRA = {a.lower() for a in [
 '0x000000000004444c5dc75cB358380D2e3dE08A90',  # Uniswap V4 PoolManager (Ethereum)
 '0x360E68faCcca8cA495c1B759Fd9EEe466db9FB32',  # Uniswap V4 PoolManager (Arbitrum)
 '0x498581fF718922c3f8e6A244956aF099B2652b2b',  # Uniswap V4 PoolManager (Base)
 '0xE592427A0AEce92De3Edee1F18E0157C05861564',  # Uniswap V3 SwapRouter
 '0x68b3465833fb72A70ecDF485E0e4C7bD8665Fc45',  # Uniswap SwapRouter02 (Ethereum)
 '0x2626664c2603336E57B271c5C0b26F421741e481',  # Uniswap SwapRouter02 (Base)
 '0x13f4EA83D0bd40E75C8222255bc855a974568Dd4',  # PancakeSwap SmartRouter (BSC)
 '0xC36442b4a4522E871399CD717aBDD847Ab11FE88',  # Uniswap V3 NonfungiblePositionManager
 '0x03a520b32C04BF3bEEf7BEb72E919cf822Ed34f1',  # Uniswap V3 NonfungiblePositionManager (Base)
 '0x46A15B0b27311cedF172AB29E4f4766fbE7F4364',  # PancakeSwap V3 NonfungiblePositionManager (BSC)
 '0xc2132D05D31c914a87C6611C10748AEb04B58e8F',  # USDT (Polygon)
 '0x82aF49447D8a07e3bd95BD0d56f35241523fBab1',  # WETH (Arbitrum)
]}
SUPPLY = {'ethereum': 1.3e8, 'arbitrum': 1.3e8, 'base': 1.3e8, 'optimism': 1.3e8, 'bsc': 1.6e8, 'polygon': 1.1e10}
R = {}
for l in open(RESULTS):
    if l.strip():
        x = json.loads(l); R[x['cid']] = x
rows = []
for r in sorted(R.values(), key=lambda r: (r['group'], r['label'], r['cid'])):
    if not r['found']:
        continue
    t = [re.sub(r'\x1b\[[0-9;]*m', '', s) for s in r['tail']]
    i = max([j for j, s in enumerate(t) if 'Found vulnerabilities' in s] or [0])
    body = t[i + 1:]
    desc = next((s for s in body if s.strip().startswith('[')), '')
    kind = re.match(r'\s*\[([^\]]+)\]', desc).group(1) if desc else '?'
    top = [s for s in body if re.search(r'^\s*[├└]─\[1\]', s)]                 # first-level calls of the trace
    called = [m.group(1).lower() for s in top for m in [re.search(r'(0x[0-9a-fA-F]{40})\.', s)] if m]
    target = r['address'].lower()
    bucket, why = 'PLAUSIBLE', 'fuzzed contract\'s own logic'
    if kind == 'Fund Loss':
        amt = float(re.search(r'earn ([0-9.]+)', desc).group(1))
        if amt > SUPPLY.get(r['chain'], 1.3e8):
            bucket, why = 'ART-MAG', 'claimed profit above the coin\'s total supply'
        elif called and all(c in INFRA for c in called):
            bucket, why = 'ART-INFRA', 'profit taken from canonical infrastructure only'
        elif any(re.search(r'unwrap(WETH9|WNativeToken)|refund(ETH|NativeToken)', s) for s in top) and \
             any(re.search(r'\.(deposit|transfer|transferFrom)\(|swapExactETHForTokens', s) for s in top):
            bucket, why = 'ART-SWEEP', 'fuzzer\'s own wrapped-native deposit swept back by design'
        elif target not in called and not any(target in s.lower() for s in body):
            bucket, why = 'ART-INFRA', 'fuzzed contract not involved in the profit'
    elif kind == 'Arbitrary Call':
        src = re.search(r'from "(0x[0-9a-f]{40})"', desc).group(1).lower()
        if src in INFRA:
            bucket, why = 'ART-INFRA', 'call made by canonical router (by design)'
    elif kind == 'Imbalanced Uniswap Pair':
        m = re.search(r'from \((\d+), (\d+)\) to \((\d+), (\d+)\)', desc)
        if m:
            a0, b0, a1, b1 = map(int, m.groups())
            rel = max(abs(a1 - a0) / max(a0, 1), abs(b1 - b0) / max(b0, 1))
            if rel < 1e-3:
                bucket, why = 'ART-MAG', f'reserve change {rel:.2e} (< 0.1%)'
            else:
                why = f'reserve change {rel:.1%} via the token\'s own functions'
    rows.append({'cid': r['cid'], 'group': r['group'], 'label': r['label'], 'chain': r['chain'],
                 'kind': kind, 'bucket': bucket, 'rule': why})
with open(OUTCSV, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
