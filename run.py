"""Run the financial ledger application."""
import os

# Set up the app context before importing (needed for app package)
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app import db
from app.models import User, Currency, LedgerEntry, AuditLog

app = create_app()


def _seed_currencies():
    """Ensure KES and USD exist as active currencies."""
    defaults = [("KES", "Ksh"), ("USD", "$")]
    for code, symbol in defaults:
        if not Currency.query.filter_by(code=code).first():
            db.session.add(Currency(code=code, symbol=symbol, is_active=True))
    db.session.commit()


@app.cli.command("init-db")
def init_db():
    """Create database tables and an admin user if none exists."""
    with app.app_context():
        db.create_all()
        _seed_currencies()
        admin = User.query.filter_by(role="admin").first()
        if not admin:
            admin = User(username="admin", email="admin@ledger.local")
            admin.set_password("admin123")
            admin.role = "admin"
            db.session.add(admin)
            db.session.commit()
            print("Created admin user: username=admin, password=admin123")
        else:
            print("Admin user already exists.")
        print("Database initialized.")


@app.cli.command("clear-db")
def clear_db():
    """Clear all data: ledger entries, audit logs, users. Re-seeds currencies and admin."""
    with app.app_context():
        db.create_all()
        deleted_entries = LedgerEntry.query.delete()
        deleted_audits = AuditLog.query.delete()
        deleted_users = User.query.delete()
        db.session.commit()
        _seed_currencies()
        admin = User(username="admin", email="admin@ledger.local")
        admin.set_password("admin123")
        admin.role = "admin"
        db.session.add(admin)
        db.session.commit()
        print(f"Cleared: {deleted_entries} entries, {deleted_audits} audit logs, {deleted_users} users.")
        print("Re-seeded currencies and admin. Login: admin / admin123")


@app.cli.command("seed-test-data")
def seed_test_data():
    """Add mock users and ledger entries for testing CSV/PDF export."""
    with app.app_context():
        db.create_all()
        _seed_currencies()

        # 3 mock users with distinct roles
        mock_users = [
            ("finance_mgr", "Finance Manager", "finance@ledger.test", "Finance Manager"),
            ("support_staff", "Support Staff", "support@ledger.test", "Support Staff"),
            ("audit_lead", "Audit Lead", "audit@ledger.test", "Audit Lead"),
        ]
        users_created = []
        for username, name, email, role in mock_users:
            u = User.query.filter_by(username=username).first()
            if not u:
                u = User(username=username, name=name, email=email, role=role)
                u.set_password("test123")
                db.session.add(u)
                db.session.flush()
                users_created.append(u)
                print(f"Created user: {name} ({username})")
            else:
                users_created.append(u)

        db.session.commit()
        users_created = [
            User.query.filter_by(username="finance_mgr").first(),
            User.query.filter_by(username="support_staff").first(),
            User.query.filter_by(username="audit_lead").first(),
        ]
        if not all(users_created):
            print("Error: Could not create/find all 3 mock users.")
            return

        # 10+ entries: varied descriptions (long, special chars), payment methods, income/expense
        entries_data = [
            # Finance Manager
            ("credit", 50000, "Salary deposit for March 2024. Paid via RTGS from employer payroll account.", "KES", "Bank", 0),
            ("debit", 15000, "Office supplies: pens, paper, staplers & folders.", "KES", "Cash", 0),
            ("credit", 8500, "Reimbursement: Client lunch meeting at Java House. Receipt #JVH-2024-00342. Approved by manager.", "KES", "M-Pesa", 0),
            ("debit", 2500, "M-Pesa transfer to vendor — payment for printing services.", "KES", "M-Pesa", 0),
            ("credit", 12000, "Consulting fee received. Invoice #CON-101.", "KES", "Bank", 0),
            # Support Staff
            ("debit", 3500, "Transport refund (matatu + Uber). Trip to client site in Westlands.", "KES", "Cash", 1),
            ("credit", 2000, "Petty cash reimbursement — used for tea & snacks during team meeting.", "KES", "Cash", 1),
            ("debit", 45000, "Monthly rent payment. Landlord: J. Kamau. Ref: RENT-APR-24.", "KES", "Bank", 1),
            ("credit", 7500, "Overtime pay — weekend support shift (Sat 8am–6pm).", "KES", "M-Pesa", 1),
            ("debit", 1200, "Airtime & data bundle — work phone. Safaricom #254...", "KES", "M-Pesa", 1),
            # Audit Lead
            ("credit", 35000, "Audit consultancy fee. Project: Q1 2024 financial review. Paid in full.", "KES", "Bank", 2),
            ("debit", 8500, "Lunch with client — reimbursement for 3 pax at Artcaffe. Receipt attached. VAT inclusive.", "KES", "M-Pesa", 2),
            ("credit", 15000, "Training allowance — CPA CPD seminar at KCA University.", "KES", "Bank", 2),
            ("debit", 5000, "Printer cartridge & paper (HP 85A). Office depot receipt #OD-7891.", "KES", "Cash", 2),
            # Extra entries with special chars/symbols
            ("credit", 3000, "Refund: cancelled order #ORD-2024-0042. Contact: support@vendor.co.ke", "KES", "M-Pesa", 0),
            ("debit", 1800, "Misc: stamps, envelopes & courier (DHL) — 2kg package to Mombasa.", "KES", "Bank", 1),
        ]

        count = 0
        for etype, amount, desc, curr, method, user_idx in entries_data:
            user = users_created[user_idx]
            entry = LedgerEntry(
                type=etype,
                amount=amount,
                description=desc[:255],
                currency=curr,
                payment_method=method,
                user_id=user.id,
            )
            db.session.add(entry)
            count += 1

        db.session.commit()
        print(f"Created {count} ledger entries across {len(users_created)} users.")
        print("Mock users: finance_mgr/test123, support_staff/test123, audit_lead/test123")


@app.cli.command("seed-double-currency")
def seed_double_currency():
    """Add USD transactions and a mixed KES/USD user for double-currency testing."""
    with app.app_context():
        db.create_all()
        _seed_currencies()

        # User with both KES income and USD expense (mixed entry test)
        u = User.query.filter_by(username="usd_tester").first()
        if not u:
            u = User(username="usd_tester", name="USD Tester", email="usd@ledger.test", role="user")
            u.set_password("test123")
            db.session.add(u)
            db.session.commit()
            print("Created user: usd_tester (USD Tester)")
        else:
            u = User.query.filter_by(username="usd_tester").first()

        # Mixed: KES income first, then USD expense
        usd_entries = [
            ("credit", 25000, "KES salary advance received via bank transfer. This covers the local portion of March 2024 payroll before the USD portion is processed.", "KES", "Bank"),
            ("credit", 500, "International consulting fee received in USD. Client: Acme Corp. Invoice #INT-2024-0892. Payment via wire transfer to our USD account.", "USD", "Bank"),
            ("credit", 1200, "USD cash received from overseas visitor for expense reimbursement. Detailed breakdown: airport transfer $80, hotel incidentals $420, meals $350, miscellaneous $350. Receipts on file.", "USD", "Cash"),
            ("debit", 180, "USD expense: Online software subscription (Annual plan). Service: Project management tool. Billed in USD. This is a recurring expense that we track separately from KES operations.", "USD", "Bank"),
            ("debit", 95, "USD cash payment for international conference registration. Event: FinTech Summit 2024. Registration fee was $95. Receipt #FTS-2024-00421. This expense is separate from our KES budget.", "USD", "Cash"),
            ("credit", 800, "USD payment received for freelance design work. Client paid via PayPal, withdrawn to USD bank account. Project: Brand refresh for export client. Invoice #DES-USD-001.", "USD", "Bank"),
            ("debit", 250, "USD bank transfer for imported office equipment. Supplier: Global Office Supplies Ltd. Order #GOS-2024-3341. Partial payment; balance due upon delivery. Customs and shipping in separate KES entry.", "USD", "Bank"),
        ]

        count = 0
        for etype, amount, desc, curr, method in usd_entries:
            entry = LedgerEntry(
                type=etype,
                amount=amount,
                description=desc[:255],
                currency=curr,
                payment_method=method,
                user_id=u.id,
            )
            db.session.add(entry)
            count += 1

        db.session.commit()
        print(f"Created {count} double-currency entries for usd_tester.")
        print("User usd_tester has: KES income + USD income/expense (Cash & Bank).")
        print("Login: usd_tester/test123 — Test Insufficient Funds by adding USD expense > USD balance.")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        _seed_currencies()
        # Migrate existing DBs (adds timezone, updated_at, audit_logs)
        uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
        if uri.startswith("sqlite:///"):
            db_path = uri.replace("sqlite:///", "")
            if not os.path.isabs(db_path):
                db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), db_path)
            try:
                from app.migrate_db import migrate
                migrate(str(db_path))
            except Exception as e:
                print(f"Migration note: {e}")
        if not User.query.filter_by(role="admin").first():
            admin = User(username="admin", email="admin@ledger.local")
            admin.set_password("admin123")
            admin.role = "admin"
            db.session.add(admin)
            db.session.commit()
            print("Created admin user: username=admin, password=admin123")
    app.run(debug=True, port=5000)
