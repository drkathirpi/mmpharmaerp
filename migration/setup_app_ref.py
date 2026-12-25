"""Give every entry made in the app a reference that the server accepts only once, so a dropped connection cannot create it twice.

  cd frappe-bench/sites && ../env/bin/python setup_app_ref.py --site SITE            rehearse on the newest real bill, undo everything
  cd frappe-bench/sites && ../env/bin/python setup_app_ref.py --site SITE --commit   add the field
"""
import argparse, json
import frappe

DOCTYPES = ["Sales Invoice", "Purchase Invoice", "Payment Entry", "Stock Entry"]


def add_fields():
    from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
    f = dict(fieldname="app_ref", label="App reference", fieldtype="Data", unique=1, no_copy=1, hidden=1, read_only=1, print_hide=1, insert_after="amended_from")
    create_custom_fields({d: [dict(f)] for d in DOCTYPES}, update=True)
    for d in DOCTYPES:
        idx = frappe.db.sql(f"show index from `tab{d}` where Column_name='app_ref' and Non_unique=0")
        print(" ", d, "field ready, unique index:", bool(idx))


def rehearse():
    from frappe.desk.form.save import savedocs
    def save(doc, action):
        frappe.local.response = frappe._dict(docs=[])
        savedocs(json.dumps(doc, default=str), action)
        return frappe.response.docs[0]
    clean = ("name", "creation", "modified", "owner", "modified_by", "docstatus", "amended_from", "app_ref", "status", "outstanding_amount", "parent", "idx", "serial_and_batch_bundle")
    names = frappe.get_all("Sales Invoice", filters={"docstatus": 1, "is_return": 0, "update_stock": 1, "is_opening": "No"}, order_by="creation desc", limit=1, pluck="name")
    if not names:
        return print("no real bill to rehearse on")
    old = frappe.get_doc("Sales Invoice", names[0])
    new = {k: v for k, v in old.as_dict().items() if k not in clean and not isinstance(v, list)}
    new.update(doctype="Sales Invoice", set_posting_time=1, app_ref="rehearsal-1")
    for t in ("items", "taxes"):
        new[t] = [{k: v for k, v in r.as_dict().items() if k not in clean} for r in old.get(t)]
    qty = lambda: frappe.db.sql("select sum(actual_qty) from `tabBin`")[0][0]
    q0 = qty()
    d = save(new, "Save"); print("  1 corrected bill saved as draft", d.name)
    frappe.db.savepoint("dup")
    try:
        save(new, "Save"); print("  2 PROBLEM: the same entry was accepted twice")
    except Exception as e:
        print("  2 second copy refused:", type(e).__name__, str(e)[:110], "|", str(frappe.local.message_log[-1:])[:160])
        frappe.db.rollback(save_point="dup")
    old.cancel(); print("  3 old bill cancelled", old.name)
    x = frappe.get_doc("Sales Invoice", d.name).as_dict(); x["amended_from"] = old.name
    r = save(x, "Submit"); print("  4 corrected bill posted", r.name, "docstatus", r.docstatus, "total", r.grand_total, "was", old.grand_total, "| stock unchanged:", abs(qty() - q0) < 0.001)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--site", required=True); ap.add_argument("--commit", action="store_true"); a = ap.parse_args()
    frappe.init(site=a.site); frappe.connect(); frappe.set_user("Administrator")
    try:
        if a.commit:
            add_fields(); frappe.db.commit(); frappe.clear_cache(); print("COMMITTED")
        else:
            real = frappe.db.commit; frappe.db.commit = lambda *x, **k: None; frappe.enqueue = lambda *x, **k: None  # nothing may be kept
            try:
                rehearse()
            finally:
                frappe.db.rollback(); frappe.db.commit = real
    finally:
        frappe.db.rollback(); print("nothing left behind" if not a.commit else "done"); frappe.destroy()


main()
