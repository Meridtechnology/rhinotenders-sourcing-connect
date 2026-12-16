import uuid
import requests
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class RhinoConnectConfig(models.Model):
    _name = "rhino.connect.config"
    _description = "Configuration RhinoTenders Connect ERP"

    name = fields.Char(string="Libellé", required=True, default="Connexion RhinoTenders")
    base_url = fields.Char(
        string="URL API Connect",
        required=True,
        default="https://api.rhinotenders.com/api/v1/connect",
    )
    api_key = fields.Char(string="Clé API Connect", required=True)
    last_event_id = fields.Integer(string="Dernier ID événement", default=0)
    last_sync_at = fields.Datetime(string="Dernière synchronisation", readonly=True)

    def _headers(self, idempotency_key=None):
        self.ensure_one()
        url = (self.base_url or "").strip().rstrip("/")
        if not url.startswith("https://"):
            raise UserError(_("L'URL API Connect doit impérativement utiliser HTTPS."))
        headers = {
            "Authorization": f"Bearer {(self.api_key or '').strip()}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "RhinoTenders-Odoo-Connect/1.0",
        }
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        return url, headers

    @api.model
    def action_open_singleton(self):
        rec = self.search([], limit=1)
        action = {
            "type": "ir.actions.act_window",
            "name": _("RhinoTenders Connect"),
            "res_model": "rhino.connect.config",
            "view_mode": "form",
            "target": "current",
        }
        if rec:
            action["res_id"] = rec.id
        return action

    def action_test_connection(self):
        self.ensure_one()
        url, headers = self._headers()
        try:
            resp = requests.get(f"{url}/ping", headers=headers, timeout=15, verify=True, allow_redirects=False)
        except requests.RequestException as exc:
            raise UserError(_("Erreur réseau vers RhinoTenders : %s") % exc)
        if resp.status_code != 200:
            raise UserError(_("Échec de connexion RhinoTenders (HTTP %s).") % resp.status_code)
        self.last_sync_at = fields.Datetime.now()
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Connexion réussie"),
                "message": _("Clé API RhinoTenders Connect valide."),
                "type": "success",
            },
        }

    def action_sync_suppliers(self):
        self.ensure_one()
        url, headers = self._headers(idempotency_key=f"odoo-sup-{uuid.uuid4()}")
        partners = self.env["res.partner"].search([("supplier_rank", ">", 0)], limit=200)
        batch = []
        for p in partners:
            batch.append({
                "external_ref": p.ref or f"ODOO-{p.id}",
                "company_name": p.name,
                "email": p.email or None,
                "phone": p.phone or None,
                "nif": p.vat or None,
                "status": "approved",
            })
        if not batch:
            raise UserError(_("Aucun fournisseur Odoo à synchroniser."))
        try:
            resp = requests.post(
                f"{url}/suppliers/batch",
                headers=headers,
                json={"external_system": "odoo", "continue_on_error": True, "suppliers": batch},
                timeout=30,
                verify=True,
                allow_redirects=False,
            )
        except requests.RequestException as exc:
            raise UserError(_("Erreur réseau lors de la synchronisation fournisseurs : %s") % exc)
        if resp.status_code >= 400:
            raise UserError(_("Erreur de synchronisation fournisseurs (HTTP %s).") % resp.status_code)
        self.last_sync_at = fields.Datetime.now()
        return True

    def action_poll_events(self):
        self.ensure_one()
        url, headers = self._headers()
        try:
            resp = requests.get(
                f"{url}/events",
                params={"after_id": self.last_event_id, "limit": 50},
                headers=headers,
                timeout=15,
                verify=True,
                allow_redirects=False,
            )
        except requests.RequestException as exc:
            raise UserError(_("Erreur réseau lors de la lecture des événements : %s") % exc)
        if resp.status_code != 200:
            raise UserError(_("Erreur lecture événements (HTTP %s).") % resp.status_code)
        data = resp.json().get("data", {})
        events = data.get("events", [])
        # Extension point: process `events` (e.g., create purchase.order on `consultation.awarded`)
        self.last_event_id = int(data.get("next_after_id", self.last_event_id))
        self.last_sync_at = fields.Datetime.now()
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Événements synchronisés"),
                "message": _("%s événement(s) récupéré(s). Curseur actuel : %s.") % (len(events), self.last_event_id),
                "type": "info",
            },
        }
