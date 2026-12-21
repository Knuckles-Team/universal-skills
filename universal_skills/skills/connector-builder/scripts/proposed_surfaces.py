"""The recorded operation surfaces of the planned connectors (US-CONNECTOR-BUILDER-R014).

`PROPOSED_SURFACES` maps a fleet name to its operation list in the recorded format of
`api_surface.py`. The child rows of `US-CONNECTOR-BUILDER-R014` are its prose. A connector
leaves this table when its repository holds its own specs. `APPROVAL_PHRASES` ties each
destructive operation to the words of its row, so a row and its table cannot drift apart.

    python3 proposed_surfaces.py <fleet>      # print the recorded list as JSON
"""

from __future__ import annotations

import json
import sys
from typing import Any

PAGE = ("limit:integer", "starting_after")


def op(
    name: str,
    method: str,
    path: str,
    query: tuple[str, ...] = (),
    body: tuple[str, ...] = (),
    fixed: dict[str, Any] | None = None,
    destructive: bool = False,
) -> dict[str, Any]:
    """One recorded operation."""
    row: dict[str, Any] = {"name": name, "method": method, "path": path}
    for key, value in (("query", list(query)), ("body", list(body)), ("fixed", fixed or {}), ("destructive", destructive or None)):
        if value:
            row[key] = value
    return row


def _records(
    plural: str, singular: str, path: str, *, query: tuple[str, ...] = PAGE, read: str = "get"
) -> list[dict[str, Any]]:
    """The list and single-record operations of one record type. A record name that holds a write
    word (`link`) reads with `lookup`: the fleet effect gate takes such a `get` name for a write."""
    return [op(f"list_{plural}", "GET", path, query), op(f"{read}_{singular}", "GET", f"{path}/{{id}}")]


PAYMENTS = [
    *_records("products", "product", "/v1/products", query=(*PAGE, "active:boolean")),
    *_records("prices", "price", "/v1/prices", query=(*PAGE, "product", "active:boolean")),
    *_records("customers", "customer", "/v1/customers", query=(*PAGE, "email")),
    *_records("payment_links", "payment_link", "/v1/payment_links", query=(*PAGE, "active:boolean"), read="lookup"),
    *_records("checkout_sessions", "checkout_session", "/v1/checkout/sessions", query=(*PAGE, "payment_link")),
    op("list_checkout_session_line_items", "GET", "/v1/checkout/sessions/{id}/line_items", PAGE),
    *_records("payment_intents", "payment_intent", "/v1/payment_intents", query=(*PAGE, "customer")),
    *_records("charges", "charge", "/v1/charges", query=(*PAGE, "customer", "payment_intent")),
    *_records("refunds", "refund", "/v1/refunds", query=(*PAGE, "charge", "payment_intent")),
    op("get_balance", "GET", "/v1/balance"),
    *_records("balance_transactions", "balance_transaction", "/v1/balance_transactions", query=(*PAGE, "payout", "type")),
    *_records("payouts", "payout", "/v1/payouts", query=(*PAGE, "status")),
    *_records("disputes", "dispute", "/v1/disputes", query=(*PAGE, "charge")),
    *_records("tax_rates", "tax_rate", "/v1/tax_rates", query=(*PAGE, "active:boolean")),
    op("get_tax_calculation", "GET", "/v1/tax/calculations/{id}"),
    op("list_tax_calculation_line_items", "GET", "/v1/tax/calculations/{id}/line_items", PAGE),
    *_records("events", "event", "/v1/events", query=(*PAGE, "type", "created:integer")),
    op("create_product", "POST", "/v1/products", body=("name", "description?", "active?:boolean")),
    op("update_product", "POST", "/v1/products/{id}", body=("name?", "description?", "active?:boolean")),
    op("create_price", "POST", "/v1/prices", body=("product", "unit_amount:integer", "currency", "recurring?:object")),
    op("update_price", "POST", "/v1/prices/{id}", body=("nickname?", "metadata?:object")),
    op("create_payment_link", "POST", "/v1/payment_links", body=("line_items:array", "restrictions?:object", "metadata?:object")),
    op("update_payment_link", "POST", "/v1/payment_links/{id}", body=("active?:boolean", "restrictions?:object", "metadata?:object")),
    op("create_checkout_session", "POST", "/v1/checkout/sessions", body=("mode", "line_items:array", "success_url", "cancel_url?")),
    op("expire_checkout_session", "POST", "/v1/checkout/sessions/{id}/expire"),
    op("create_payment_intent", "POST", "/v1/payment_intents", body=("amount:integer", "currency", "customer?", "metadata?:object")),
    op("confirm_payment_intent", "POST", "/v1/payment_intents/{id}/confirm", body=("payment_method?",)),
    op("cancel_payment_intent", "POST", "/v1/payment_intents/{id}/cancel", body=("cancellation_reason?",)),
    op("create_tax_calculation", "POST", "/v1/tax/calculations", body=("currency", "line_items:array", "customer_details?:object")),
    op("create_refund", "POST", "/v1/refunds", body=("payment_intent?", "charge?", "amount?:integer", "reason?"), destructive=True),
    op("cancel_payout", "POST", "/v1/payouts/{id}/cancel", destructive=True),
    op("close_dispute", "POST", "/v1/disputes/{id}/close", body=("evidence?:object",), destructive=True),
    op("archive_price", "POST", "/v1/prices/{id}", fixed={"active": False}, destructive=True),
]

_SERVER_ACTION = "/v2/droplets/{droplet_id}/actions"
CLOUD_HOSTING = [
    op("list_servers", "GET", "/v2/droplets", ("page:integer", "per_page:integer", "tag_name")),
    op("get_server", "GET", "/v2/droplets/{droplet_id}"),
    op("list_server_actions", "GET", _SERVER_ACTION, ("page:integer", "per_page:integer")),
    op("get_server_action", "GET", _SERVER_ACTION + "/{action_id}"),
    op("list_server_backups", "GET", "/v2/droplets/{droplet_id}/backups", ("page:integer", "per_page:integer")),
    op("list_server_snapshots", "GET", "/v2/droplets/{droplet_id}/snapshots", ("page:integer", "per_page:integer")),
    op("list_snapshots", "GET", "/v2/snapshots", ("page:integer", "per_page:integer", "resource_type")),
    op("get_snapshot", "GET", "/v2/snapshots/{snapshot_id}"),
    op("list_images", "GET", "/v2/images", ("page:integer", "per_page:integer", "type", "private:boolean")),
    op("get_image", "GET", "/v2/images/{image_id}"),
    op("list_ssh_keys", "GET", "/v2/account/keys", ("page:integer", "per_page:integer")),
    op("get_ssh_key", "GET", "/v2/account/keys/{key_id}"),
    op("list_regions", "GET", "/v2/regions", ("page:integer", "per_page:integer")),
    op("list_sizes", "GET", "/v2/sizes", ("page:integer", "per_page:integer")),
    op("list_firewalls", "GET", "/v2/firewalls", ("page:integer", "per_page:integer")),
    op("get_firewall", "GET", "/v2/firewalls/{firewall_id}"),
    op("list_reserved_ips", "GET", "/v2/reserved_ips", ("page:integer", "per_page:integer")),
    op("get_reserved_ip", "GET", "/v2/reserved_ips/{reserved_ip}"),
    op("list_alert_policies", "GET", "/v2/monitoring/alerts", ("page:integer", "per_page:integer")),
    op("get_alert_policy", "GET", "/v2/monitoring/alerts/{alert_uuid}"),
    *[
        op(f"get_server_{metric}_metrics", "GET", f"/v2/monitoring/metrics/droplet/{path}", ("host_id", "start", "end"))
        for metric, path in (("cpu", "cpu"), ("memory", "memory_available"), ("disk", "filesystem_free"), ("bandwidth", "bandwidth"))
    ],
    op("create_server", "POST", "/v2/droplets", body=("name", "region", "size", "image", "ssh_keys?:array", "tags?:array")),
    op("create_firewall", "POST", "/v2/firewalls", body=("name", "inbound_rules?:array", "outbound_rules?:array", "droplet_ids?:array", "tags?:array")),
    op("update_firewall", "PUT", "/v2/firewalls/{firewall_id}", body=("name", "inbound_rules?:array", "outbound_rules?:array", "droplet_ids?:array", "tags?:array")),
    op("assign_firewall_servers", "POST", "/v2/firewalls/{firewall_id}/droplets", body=("droplet_ids:array",)),
    op("unassign_firewall_servers", "DELETE", "/v2/firewalls/{firewall_id}/droplets", body=("droplet_ids:array",)),
    op("assign_firewall_tags", "POST", "/v2/firewalls/{firewall_id}/tags", body=("tags:array",)),
    op("unassign_firewall_tags", "DELETE", "/v2/firewalls/{firewall_id}/tags", body=("tags:array",)),
    op("add_firewall_rules", "POST", "/v2/firewalls/{firewall_id}/rules", body=("inbound_rules?:array", "outbound_rules?:array")),
    op("remove_firewall_rules", "DELETE", "/v2/firewalls/{firewall_id}/rules", body=("inbound_rules?:array", "outbound_rules?:array")),
    op("enable_server_backups", "POST", _SERVER_ACTION, fixed={"type": "enable_backups"}),
    op("disable_server_backups", "POST", _SERVER_ACTION, fixed={"type": "disable_backups"}),
    op("snapshot_server", "POST", _SERVER_ACTION, body=("name?",), fixed={"type": "snapshot"}),
    op("create_reserved_ip", "POST", "/v2/reserved_ips", body=("region?", "droplet_id?:integer")),
    op("assign_reserved_ip", "POST", "/v2/reserved_ips/{reserved_ip}/actions", body=("droplet_id:integer",), fixed={"type": "assign"}),
    op("unassign_reserved_ip", "POST", "/v2/reserved_ips/{reserved_ip}/actions", fixed={"type": "unassign"}),
    op("create_alert_policy", "POST", "/v2/monitoring/alerts", body=("type", "description", "compare", "value:number", "window", "entities?:array", "tags?:array", "alerts:object", "enabled:boolean")),
    op("update_alert_policy", "PUT", "/v2/monitoring/alerts/{alert_uuid}", body=("type", "description", "compare", "value:number", "window", "entities?:array", "tags?:array", "alerts:object", "enabled:boolean")),
    op("delete_server", "DELETE", "/v2/droplets/{droplet_id}"),
    op("power_off_server", "POST", _SERVER_ACTION, fixed={"type": "power_off"}, destructive=True),
    op("rebuild_server", "POST", _SERVER_ACTION, body=("image",), fixed={"type": "rebuild"}, destructive=True),
    op("resize_server", "POST", _SERVER_ACTION, body=("size", "disk?:boolean"), fixed={"type": "resize"}, destructive=True),
    op("delete_snapshot", "DELETE", "/v2/snapshots/{snapshot_id}"),
    op("delete_firewall", "DELETE", "/v2/firewalls/{firewall_id}"),
    op("delete_reserved_ip", "DELETE", "/v2/reserved_ips/{reserved_ip}"),
    op("delete_alert_policy", "DELETE", "/v2/monitoring/alerts/{alert_uuid}"),
]

SHIPPING_LABELS = [
    op("list_carrier_accounts", "GET", "/carrier_accounts", ("limit:integer", "cursor")),
    op("list_carrier_services", "GET", "/carrier_accounts/{carrier_account_id}/services"),
    op("list_parcel_presets", "GET", "/parcel_presets", ("carrier",)),
    op("get_shipment", "GET", "/shipments/{shipment_id}"),
    op("list_labels", "GET", "/labels", ("limit:integer", "cursor", "shipment_id")),
    op("get_label", "GET", "/labels/{label_id}"),
    op("get_tracking_status", "GET", "/tracking/{tracking_number}", ("carrier",)),
    op("list_tracking_events", "GET", "/tracking/{tracking_number}/events", ("carrier", "cursor")),
    op("list_manifests", "GET", "/manifests", ("limit:integer", "cursor")),
    op("get_manifest", "GET", "/manifests/{manifest_id}"),
    op("validate_address", "POST", "/addresses/validate", body=("street", "city", "region", "postal_code", "country")),
    op("create_shipment", "POST", "/shipments", body=("from_address:object", "to_address:object", "parcel:object")),
    op("quote_rates", "POST", "/shipments/{shipment_id}/rates", body=("carrier_account_ids?:array",)),
    op("create_manifest", "POST", "/manifests", body=("carrier_account_id", "shipment_ids:array")),
    op("purchase_label", "POST", "/labels", body=("shipment_id", "rate_id"), destructive=True),
    op("void_label", "POST", "/labels/{label_id}/void", destructive=True),
    op("refund_label", "POST", "/labels/{label_id}/refund", destructive=True),
    op("buy_postage", "POST", "/postage", body=("carrier_account_id", "amount:number"), destructive=True),
]

PROPOSED_SURFACES: dict[str, list[dict[str, Any]]] = {
    "payments-mcp": PAYMENTS,
    "cloud-hosting-mcp": CLOUD_HOSTING,
    "shipping-labels-mcp": SHIPPING_LABELS,
}

#: The words of each fleet's row for every operation it names as approval-gated.
APPROVAL_PHRASES: dict[str, dict[str, str]] = {
    "payments-mcp": {
        "create_refund": "create a refund",
        "cancel_payout": "cancel a payout",
        "close_dispute": "close a dispute with evidence",
        "archive_price": "archive a price",
    },
    "cloud-hosting-mcp": {
        "delete_server": "delete a server",
        "power_off_server": "power off",
        "rebuild_server": "rebuild",
        "resize_server": "resize",
        "delete_snapshot": "delete a snapshot",
        "delete_firewall": "delete a firewall",
        "delete_reserved_ip": "delete a reserved IP",
        "delete_alert_policy": "delete an alert policy",
    },
    "shipping-labels-mcp": {
        "purchase_label": "purchase a label for a chosen rate",
        "void_label": "void or refund a label",
        "refund_label": "void or refund a label",
        "buy_postage": "buy postage",
    },
}


def surface_document(fleet: str) -> str:
    """The recorded list of one fleet as JSON text, the input of `--spec-surface`."""
    return json.dumps(PROPOSED_SURFACES[fleet], indent=2) + "\n"


if __name__ == "__main__":
    sys.stdout.write(surface_document(sys.argv[1]))
