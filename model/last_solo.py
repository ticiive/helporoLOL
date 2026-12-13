"""Últimas N partidas de solo/duo (fila 420), no formato da API local do cliente (pra revisão). Uso: python model/last_solo.py ticiive lett out/solo 10"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import my_matches as M

def main():
    name, tag, out = sys.argv[1], sys.argv[2], sys.argv[3]
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    os.makedirs(out, exist_ok=True)
    puuid = M.get(f"{M.REG}/riot/account/v1/accounts/by-riot-id/{M.urllib.parse.quote(name)}/{M.urllib.parse.quote(tag)}")["puuid"]
    ids = M.get(f"{M.REG}/lol/match/v5/matches/by-puuid/{puuid}/ids?queue=420&start=0&count={n}") or []
    for mid in ids:
        m = M.get(f"{M.REG}/lol/match/v5/matches/{mid}"); t = M.get(f"{M.REG}/lol/match/v5/matches/{mid}/timeline")
        me = next(p for p in m["info"]["participants"] if p.get("puuid") == puuid)
        g = M.convert_game(m, puuid)
        # nome dos campeões, pra ler sem tabela de ids
        g["champNames"] = {p["participantId"]: p["championName"] for p in m["info"]["participants"]}
        tl = M.convert_timeline(t, me["participantId"])
        # compras e níveis de habilidade do jogador (pra ver build e primeira volta)
        buys = [[e["timestamp"] // 1000, e["type"], e.get("itemId")] for f in t["info"]["frames"] for e in f.get("events", [])
                if e.get("participantId") == me["participantId"] and e["type"] in ("ITEM_PURCHASED", "ITEM_SOLD", "ITEM_UNDO")]
        json.dump({"game": g, "timeline": tl, "buys": buys}, open(os.path.join(out, f"{mid}.json"), "w"), separators=(",", ":"))
        print(mid, me["championName"], me["win"], flush=True)
    json.dump(ids, open(os.path.join(out, "ids.json"), "w"))

if __name__ == "__main__":
    main()
