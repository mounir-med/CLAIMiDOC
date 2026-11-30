"""Bot Telegram (aiogram 3). Commandes : /start /ask /analyze /history /claims /create_request /approve /cancel."""
from __future__ import annotations

import asyncio
import io
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

from app.bot.api_client import ApiClient, ApiError
from app.bot.formatting import fmt_answer, fmt_damage, fmt_draft, fmt_history
from app.core.config import get_settings

log = logging.getLogger("claimidoc.bot")
dp = Dispatcher()
api: ApiClient | None = None
PENDING: dict[str, dict] = {}  # tg_id -> {"thread_id","hash","invoice":{claim_ref: dict}}


def _tg(m: Message) -> str:
    return str(m.from_user.id)


async def guarded(m: Message, coro):
    try:
        await m.answer(await coro)
    except ApiError as e:
        msgs = {401: "Session expirée, réessayez.", 403: "⛔ Action non autorisée pour votre rôle.", 429: "Trop de requêtes, patientez une minute."}
        await m.answer(msgs.get(e.status, f"Erreur : {e.detail}"))


@dp.message(Command("start"))
async def start(m: Message, command: CommandObject):
    if command.args:
        try:
            await api.link(_tg(m), command.args.strip())
            return await m.answer("✅ Compte associé. Envoyez /ask suivi de votre question.")
        except ApiError as e:
            return await m.answer(f"Association impossible : {e.detail}")
    await m.answer("Bienvenue sur CLAIMiDOC. Générez un code dans l'application web (Profil → Telegram) puis envoyez /start <code>.\n"
                   "Les réponses sont des aides à la décision.")


@dp.message(Command("ask"))
async def ask(m: Message, command: CommandObject):
    if not command.args:
        return await m.answer("Usage : /ask <question>")
    async def run():
        return fmt_answer(await api.call(_tg(m), "POST", "/ask", json={"question": command.args}))
    await guarded(m, run())


@dp.message(F.photo)
async def photo(m: Message, bot: Bot):
    """Photo + légende « D-42 » (dégâts) ou « facture D-42 » (facture)."""
    cap = (m.caption or "").strip()
    is_inv = cap.lower().startswith("facture ")
    ref = cap.split(maxsplit=1)[1] if is_inv and len(cap.split()) > 1 else cap
    if not ref:
        return await m.answer("Ajoutez en légende la référence du dossier (ex. D-42, ou « facture D-42 »).")
    buf = io.BytesIO()
    await bot.download(m.photo[-1], destination=buf)

    async def run():
        files = {"file": ("photo.jpg", buf.getvalue(), "image/jpeg")}
        if is_inv:
            inv = await api.call(_tg(m), "POST", f"/claims/{ref}/invoice", files=files)
            if inv.get("clarification"):
                return "⚠️ " + inv["clarification"]
            PENDING.setdefault(_tg(m), {}).setdefault("invoice", {})[ref] = inv
            return f"Facture {inv['number']} : {inv['total_ttc']} EUR ({len(inv['lines'])} lignes). Vérifiez, puis /create_request."
        return fmt_damage(await api.call(_tg(m), "POST", f"/claims/{ref}/photos", files=files))
    await guarded(m, run())


@dp.message(Command("analyze"))
async def analyze(m: Message):
    await m.answer("Envoyez une photo avec la référence du dossier en légende (ex. D-42).")


@dp.message(Command("history"))
async def history(m: Message, command: CommandObject):
    async def run():
        return fmt_history(await api.call(_tg(m), "GET", f"/policies/{(command.args or '').strip()}/history"))
    await guarded(m, run())


@dp.message(Command("claims"))
async def claims(m: Message, command: CommandObject):
    async def run():
        return fmt_history(await api.call(_tg(m), "GET", f"/policies/{(command.args or '').strip()}/open-claims"))
    await guarded(m, run())


@dp.message(Command("create_request"))
async def create_request(m: Message, command: CommandObject):
    parts = (command.args or "").split()
    if len(parts) != 3:
        return await m.answer("Usage : /create_request <contrat> <dossier> <type> (bris_pare_chocs|collision|bris_glace)")
    policy, ref, dmg = parts

    async def run():
        inv = PENDING.get(_tg(m), {}).get("invoice", {}).get(ref)
        if not inv:
            return f"Envoyez d'abord la facture : photo avec la légende « facture {ref} »."
        s = await api.call(_tg(m), "POST", "/workflow/start", json={"policy_id": policy, "claim_ref": ref, "claim_date": inv.get("claim_date") or inv["date"],
                                                                     "damage_type": dmg, "invoice": inv})
        PENDING.setdefault(_tg(m), {}).update(thread_id=s["thread_id"], hash=s["draft_hash"])
        tail = f"\n\nPour approuver : /approve {s['draft_hash'][:8]}  — pour abandonner : /cancel" if s["awaiting_approval"] else ""
        return fmt_draft(s) + tail
    await guarded(m, run())


@dp.message(Command("approve"))
async def approve(m: Message, command: CommandObject):
    st = PENDING.get(_tg(m), {})
    if not st.get("thread_id"):
        return await m.answer("Aucun brouillon en attente.")
    if (command.args or "").strip() != st["hash"][:8]:  # confirmation explicite : le hash du contenu doit être recopié
        return await m.answer(f"Confirmation requise : envoyez /approve {st['hash'][:8]} pour approuver ce brouillon exact.")

    async def run():
        s = await api.call(_tg(m), "POST", f"/workflow/{st['thread_id']}/decision", json={"decision": "approve", "draft_hash": st["hash"], "confirm": True})
        PENDING[_tg(m)].pop("thread_id", None)
        return f"✅ Demande créée : {s['result']['request_id']}" if s["status"] == "created" else f"Statut : {s['status']} {s.get('errors', '')}"
    await guarded(m, run())


@dp.message(Command("cancel"))
async def cancel(m: Message):
    st = PENDING.get(_tg(m), {})
    if not st.get("thread_id"):
        return await m.answer("Rien à annuler.")

    async def run():
        await api.call(_tg(m), "POST", f"/workflow/{st['thread_id']}/decision", json={"decision": "cancel"})
        PENDING[_tg(m)].pop("thread_id", None)
        return "Demande annulée. Rien n'a été créé."
    await guarded(m, run())


async def main() -> None:
    global api
    import os

    s = get_settings()
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    api = ApiClient(os.environ.get("API_BASE_URL", "http://localhost:8000"), s.require("bot_api_key"))
    await dp.start_polling(Bot(token))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
