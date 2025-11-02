import requests
from datetime import datetime, timezone, timedelta
import logging

logger = logging.getLogger(__name__)


class BitrixAPI:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')

    def call(self, method, params=None):
        url = f"{self.base_url}/{method}"
        try:
            r = requests.post(url, json=params or {}, timeout=15)
            r.raise_for_status()
            data = r.json()
            if 'error' in data:
                logger.error("Bitrix error: %s", data)
            return data
        except Exception as e:
            logger.exception("Bitrix call failed: %s %s", url, e)
            return {}

    def get_leads(self, status_id):
        params = {
            "filter": {"STATUS_ID": status_id},
            "select": ["ID", "TITLE", "DATE_CREATE", "PHONE"],
            "order": {"DATE_CREATE": "ASC"},
            "start": -1
        }
        resp = self.call("crm.lead.list", params)
        return resp.get('result', [])

    def update_lead_comment(self, lead_id, comment):
        lead = self.call("crm.lead.get", {"ID": int(lead_id)}).get("result")
        if not lead:
            return False
        current = lead.get("COMMENTS") or ""
        new_comment = (current + "\n" + comment).strip()
        params = {"ID": int(lead_id), "FIELDS": {"COMMENTS": new_comment}}
        resp = self.call("crm.lead.update", params)
        return resp.get("result") is True

    def create_task(self, title, description, responsible_id, deadline):
        iso = deadline.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S%z")
        params = {
            "fields": {
                "TITLE": title,
                "DESCRIPTION": description,
                "RESPONSIBLE_ID": responsible_id,
                "DEADLINE": iso
            }
        }
        resp = self.call("tasks.task.add", params)
        return resp.get("result")

    # @staticmethod
    # def filter_expired_leads(leads, hours=2):
    #     now = datetime.now(timezone.utc)
    #     cutoff = now - timedelta(hours=hours)
    #     filtered = []
    #     for l in leads:
    #         date_str = l.get("DATE_CREATE")
    #         try:
    #             dt = datetime.fromisoformat(date_str)
    #         except Exception:
    #             try:
    #                 dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    #             except Exception:
    #                 dt = None
    #         if dt and dt <= cutoff:
    #             filtered.append(l)
    #     return filtered

    @staticmethod
    def filter_expired_leads(leads, seconds=10):
        now = datetime.now(timezone.utc)
        cutoff = now - timedelta(seconds=seconds)
        filtered = []
        for l in leads:
            date_str = l.get("DATE_CREATE")
            try:
                dt = datetime.fromisoformat(date_str)
            except Exception:
                try:
                    dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
                except Exception:
                    dt = None
            if dt and dt <= cutoff:
                filtered.append(l)
        return filtered
